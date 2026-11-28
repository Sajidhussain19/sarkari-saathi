"""Sarkari Saathi API + static frontend."""
from __future__ import annotations

import base64
import logging
import os
import re
import time
from collections import defaultdict, deque
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import extract, providers, store
from .pdf import render_pdf
from .schemes import FIELD_BY_ID, FLOWS, SCHEMES, public_config, scheme_fields

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("saathi")

app = FastAPI(title="Sarkari Saathi", version="1.0.0")

# ------------------------------------------------------------ guard rails
_hits: dict[str, deque] = defaultdict(deque)
_daily = {"day": time.strftime("%Y-%m-%d"), "count": 0}
RATE_PER_MIN = int(os.getenv("RATE_LIMIT_PER_MIN", "90"))
DAILY_CAP = int(os.getenv("PROVIDER_DAILY_CAP", "3000"))


def _allow_paid(request: Request) -> bool:
    """Per-IP rate limit + global daily cap on paid API calls. Over the limit -> free fallback."""
    ip = request.client.host if request.client else "?"
    now = time.time()
    q = _hits[ip]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= RATE_PER_MIN:
        return False
    today = time.strftime("%Y-%m-%d")
    if _daily["day"] != today:
        _daily.update(day=today, count=0)
    if _daily["count"] >= DAILY_CAP:
        return False
    q.append(now)
    _daily["count"] += 1
    return True


# ------------------------------------------------------------ models
class TTSIn(BaseModel):
    text: str = Field(max_length=2400)
    lang: str = "hi"


class UnderstandIn(BaseModel):
    step: str  # intent | yesno | field
    text: str = Field(max_length=1000)
    lang: str = "hi"
    field_id: str | None = None


class FieldValue(BaseModel):
    value: str | None = None
    value_en: str | None = None


class ApplicationIn(BaseModel):
    lang: str = "hi"
    scheme: str
    data: dict[str, FieldValue]
    docs: dict[str, str] = {}  # doc_id -> data URL (jpeg)


class EventIn(BaseModel):
    session: str = Field(max_length=40)
    type: str = Field(max_length=30)
    lang: str | None = None
    scheme: str | None = None
    field: str | None = Field(None, max_length=40)
    detail: str | None = Field(None, max_length=60)
    ms: int | None = None


class StatusIn(BaseModel):
    status: str
    reason: str | None = None


# ------------------------------------------------------------ routes
@app.get("/api/health")
def health():
    return {"ok": True, "providers": providers.status()}


@app.get("/api/config")
def config():
    return {**public_config(), "providers": providers.status()}


@app.post("/api/stt")
async def stt(request: Request, file: UploadFile = File(...), lang: str | None = Form(None)):
    if not providers.status()["sarvam"]:
        return JSONResponse({"error": "key not set", "fallback": "browser"}, status_code=503)
    if not _allow_paid(request):
        return JSONResponse({"error": "limit reached", "fallback": "browser"}, status_code=429)
    audio = await file.read()
    if len(audio) > 5_000_000:
        raise HTTPException(413, "audio too long")
    res = await providers.sarvam_stt(audio, file.filename or "a.webm", lang)
    if res is None:
        return JSONResponse({"error": "provider unavailable", "fallback": "browser"}, status_code=503)
    log.info("stt ok lang=%s chars=%d", res["lang"], len(res["transcript"]))
    return res


@app.post("/api/tts")
async def tts(body: TTSIn, request: Request):
    if not providers.status()["sarvam"]:
        return JSONResponse({"error": "key not set", "fallback": "browser"}, status_code=503)
    if not _allow_paid(request):
        return JSONResponse({"error": "limit reached", "fallback": "browser"}, status_code=429)
    audio = await providers.sarvam_tts(body.text, body.lang)
    if not providers.b64_ok(audio):
        return JSONResponse({"error": "provider unavailable", "fallback": "browser"}, status_code=503)
    return {"audio": audio, "mime": "audio/wav"}


@app.post("/api/understand")
async def understand(body: UnderstandIn, request: Request):
    text = extract.normalize(body.text)
    out: dict = {"text": text, "command": extract.detect_command(text)}
    if body.step == "yesno":
        out["answer"] = extract.parse_yes_no(text)
    elif body.step == "intent":
        res = extract.detect_intent(text)
        res["source"] = "rules"
        if res["confidence"] < 0.7 and providers.status()["openai"] and _allow_paid(request):
            llm = await providers.openai_intent(text, list(SCHEMES))
            if llm and llm["scheme"] and llm["confidence"] >= res["confidence"]:
                res = {**llm, "source": "llm"}
        out.update(res)
    elif body.step == "field":
        f = FIELD_BY_ID.get(body.field_id or "")
        if not f:
            raise HTTPException(400, "unknown field")
        rule = extract.extract_field(f["type"], text)
        result = {**rule, "value_en": None, "source": "rules"}
        # Numbers, dates and codes: a valid deterministic parse wins. The LLM is only a fallback here,
        # because a confident-but-wrong digit (62 heard as 72) is worse than asking again.
        exact = f["type"] in ("age", "date", "phone", "aadhaar", "account", "ifsc")
        # Short, clean names and places ("कमला देवी", "mera naam Kamla Devi hai") are handled by the rules too,
        # which saves a model round trip on most answers. Longer or chattier replies still go to the LLM.
        short_clean = (f["type"] in ("name", "text") and rule["error"] is None
                       and len(str(rule["value"]).split()) <= 3 and len(text.split()) <= 7)
        if (exact or short_clean) and rule["error"] is None:
            if short_clean and re.fullmatch(r"[A-Za-z .]+", str(rule["value"])):
                result["value_en"] = rule["value"]
            out["field"] = result
            log.info("field %s source=rules error=None", f["id"])
            return out
        if providers.status()["openai"] and _allow_paid(request):
            llm = await providers.openai_extract(f["type"], f["label"]["en"], text)
            if llm and llm["value"]:
                v = llm["value"]
                if f["type"] in ("phone", "aadhaar", "account"):
                    v = re.sub(r"\D", "", v)
                if f["type"] == "ifsc":
                    v = v.upper().replace(" ", "")
                err = extract.validate(f["type"], v)
                # Trust the LLM only when its answer passes the same validator; otherwise keep the rule result.
                if err is None or result["error"] is not None:
                    result = {"value": v, "value_en": llm.get("value_en"), "error": err, "source": "llm"}
        out["field"] = result
        log.info("field %s source=%s error=%s", f["id"], result["source"], result["error"])
    else:
        raise HTTPException(400, "unknown step")
    return out


@app.post("/api/applications")
def create_application(body: ApplicationIn):
    if body.scheme not in FLOWS:
        raise HTTPException(400, "scheme not available")
    errors = {}
    clean = {}
    for f in scheme_fields(body.scheme):
        fv = body.data.get(f["id"])
        val = fv.value if fv else None
        err = extract.validate(f["type"], val)
        if err:
            errors[f["id"]] = err
        clean[f["id"]] = {"value": val, "value_en": fv.value_en if fv else None}
    age = clean.get("age", {}).get("value")
    if "age" not in errors and age and int(age) < FLOWS[body.scheme]["min_age"]:
        errors["age"] = "below_min_age"
    if errors:
        return JSONResponse({"errors": errors}, status_code=422)
    app_id = store.create(body.lang, body.scheme, clean, list(body.docs))
    for doc_id, url in body.docs.items():
        m = re.match(r"data:image/\w+;base64,(.+)", url or "")
        if m and len(m.group(1)) < 4_000_000:
            store.save_doc(app_id, re.sub(r"\W", "", doc_id), base64.b64decode(m.group(1)))
    log.info("application created %s docs=%d", app_id, len(body.docs))
    return {"id": app_id}


@app.get("/api/applications/{app_id}")
def get_application(app_id: str):
    a = store.get(app_id)
    if not a:
        raise HTTPException(404, "not found")
    return {"id": a["id"], "status": a["status"], "reason": a["reason"], "created": a["created"], "scheme": a["scheme"]}


@app.get("/api/applications/{app_id}/pdf")
def application_pdf(app_id: str):
    a = store.get(app_id)
    if not a:
        raise HTTPException(404, "not found")
    return Response(render_pdf(a), media_type="application/pdf",
                    headers={"Content-Disposition": f'inline; filename="{a["id"]}.pdf"'})


@app.post("/api/events")
def event(body: EventIn):
    # Anonymous funnel events (no personal data) for the impact metrics.
    store.add_event(body.session, body.type, body.lang, body.scheme, body.field, body.detail, body.ms)
    return {"ok": True}


def _admin_ok(request: Request):
    token = os.getenv("ADMIN_TOKEN", "").strip()
    if token and request.query_params.get("token") != token:
        raise HTTPException(401, "admin token required")


@app.get("/api/admin/applications")
def admin_list(request: Request):
    _admin_ok(request)
    return store.list_all()


@app.get("/api/admin/metrics")
def admin_metrics(request: Request):
    _admin_ok(request)
    return store.metrics()


@app.post("/api/admin/applications/{app_id}/status")
def admin_status(app_id: str, body: StatusIn, request: Request):
    _admin_ok(request)
    if not store.set_status(app_id, body.status, body.reason):
        raise HTTPException(400, "bad id or status")
    return {"ok": True}


# ------------------------------------------------------------ frontend
STATIC = Path(os.getenv("STATIC_DIR", Path(__file__).resolve().parent.parent / "static"))
if STATIC.exists():
    app.mount("/assets", StaticFiles(directory=STATIC / "assets"), name="assets")

    @app.get("/{path:path}")
    def spa(path: str):
        f = STATIC / path
        if path and f.is_file():
            return FileResponse(f)
        return FileResponse(STATIC / "index.html")
