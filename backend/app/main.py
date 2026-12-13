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

from . import offices, call, extract, nlu, providers, store, telephony
from .pdf import render_pdf
from .schemes import FIELD_BY_ID, FLOWS, SCHEMES, public_config, scheme_fields

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("saathi")

app = FastAPI(title="Sarkari Saathi", version="2.0.0")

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
    consent: bool = False
    office_id: str | None = None
    registration: str | None = None  # pensions: "new" or "existing"


class CallStartIn(BaseModel):
    channel: str = "sim"
    office: str | None = None


class CallTurnIn(BaseModel):
    session: str = Field(max_length=40)
    text: str = Field("", max_length=1000)
    digits: str = Field("", max_length=40)


class CallMeIn(BaseModel):
    to: str = Field(min_length=10, max_length=16)


class OperatorSubmitIn(BaseModel):
    portal_ref: str = Field(min_length=3, max_length=60)


class OperatorReturnIn(BaseModel):
    reason: str = Field(min_length=3, max_length=200)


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
    portal_ref: str | None = None


# ------------------------------------------------------------ routes
@app.on_event("startup")
def _seed_demo():
    from . import db
    db.init_postgres()  # Supabase if DATABASE_URL is set; SQLite otherwise
    if os.getenv("SEED_DEMO", "1") != "0":
        n = store.seed_samples_if_empty()
        if n:
            log.info("seeded %d sample applications for the demo", n)


@app.get("/api/health")
def health():
    from . import db
    return {"ok": True, "providers": providers.status(), "phone": telephony.configured(), "database": db.BACKEND,
            "tracing": bool(os.getenv("LANGSMITH_API_KEY"))}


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
    if body.step not in ("intent", "yesno", "field"):
        raise HTTPException(400, "unknown step")
    if body.step == "field" and body.field_id not in FIELD_BY_ID:
        raise HTTPException(400, "unknown field")
    llm_ok = body.step == "yesno" or _allow_paid(request)
    return await nlu.understand(body.step, body.text, body.field_id, allow_llm=llm_ok)


@app.post("/api/applications")
async def create_application(body: ApplicationIn, request: Request):
    if body.scheme not in FLOWS:
        raise HTTPException(400, "scheme not available")
    if not body.consent:
        return JSONResponse({"errors": {"consent": "consent_required"}}, status_code=422)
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
    if _allow_paid(request):
        clean = await nlu.add_english_spellings(clean, {f["id"]: f["type"] for f in scheme_fields(body.scheme)})
    if body.registration in ("new", "existing"):
        clean["registration"] = {"value": body.registration, "value_en": None}
    app_id = store.create(body.lang, body.scheme, clean, list(body.docs), channel="web", consent=True, office_id=body.office_id)
    for doc_id, url in body.docs.items():
        m = re.match(r"data:image/\w+;base64,(.+)", url or "")
        if m and len(m.group(1)) < 4_000_000:
            store.save_doc(app_id, re.sub(r"\W", "", doc_id), base64.b64decode(m.group(1)))
    log.info("application created %s docs=%d", app_id, len(body.docs))
    return {"id": app_id, "visit": store.visit_info(store.get(app_id), body.lang)}


@app.get("/api/offices")
def list_offices(lang: str = "en", district: str = ""):
    """Offices to choose from, the nearest first, each with the next estimated visit time."""
    best = offices.match(district) if district else None
    out = []
    for o in offices.OFFICES:
        at = store.next_visit(o["id"])
        out.append({**offices.public(o, lang), "next_at": at, "when": offices.when(at, lang),
                    "waiting": len(store.booked(o["id"])), "nearest": o["id"] == best})
    out.sort(key=lambda x: (not x["nearest"],))
    return {"offices": out}


@app.get("/api/applications/{app_id}")
def get_application(app_id: str, lang: str | None = None):
    a = store.get(app_id)
    if not a:
        raise HTTPException(404, "not found")
    return {"id": a["id"], "status": a["status"], "reason": a["reason"], "created": a["created"], "scheme": a["scheme"],
            "channel": a.get("channel") or "web", "visit": store.visit_info(a, lang or a["lang"])}


@app.get("/api/applications/{app_id}/pdf")
def application_pdf(app_id: str, request: Request):
    a = store.get(app_id)
    if not a:
        raise HTTPException(404, "not found")
    if a["scheme"] == "ration_card":
        a = _masked_card(a)
    return Response(render_pdf(a, _base_url(request)), media_type="application/pdf",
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
    if not store.set_status(app_id, body.status, body.reason, body.portal_ref):
        raise HTTPException(400, "bad id or status")
    return {"ok": True}


# ------------------------------------------------------------ operator (MeeSeva / CSC counter)
def _masked_card(a):
    data = a["data"]
    card = data.get("ration_card_no")
    if not card:
        return a
    number = str(card.get("value") or "")
    masked = "XXXX " + number[-4:] if len(number) > 4 else "XXXX"
    return {**a, "data": {**data, "ration_card_no": {**card, "value": masked, "value_en": None}}}


def _operator_ok(request: Request):
    token = os.getenv("OPERATOR_TOKEN", "").strip() or os.getenv("ADMIN_TOKEN", "").strip()
    if token and request.query_params.get("token") != token and request.headers.get("x-operator-token") != token:
        raise HTTPException(401, "operator token required")


class AvailabilityIn(BaseModel):
    shop: str = Field(min_length=1, max_length=12)
    start: str = Field(pattern=r"^\d{1,2}:\d{2}$")  # "16:00"
    end: str = Field(pattern=r"^\d{1,2}:\d{2}$")


def _mins(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


@app.get("/api/operator/availability")
def get_availability(request: Request, shop: str):
    """The officer's hours today at this ration shop, its 5-minute slots, and how many are left."""
    _operator_ok(request)
    win = store.get_availability(f"shop:{shop.strip()}")
    return {"shop": shop, "set": bool(win), **({k: win[k] for k in ("start", "end", "start_min", "end_min", "booked", "left",
                                                                    "minutes_per_person")} | {"slots": len(win["slots"])} if win else {})}


@app.post("/api/operator/availability")
def set_availability(request: Request, body: AvailabilityIn):
    """Officer: 'I am available today from 16:00 to 17:00' -> 12 slots of 5 minutes; the 13th person is told it is full."""
    _operator_ok(request)
    s, e = _mins(body.start), _mins(body.end)
    if not (0 <= s < e <= 24 * 60):
        raise HTTPException(422, "end must be after start")
    shop = re.sub(r"\D", "", body.shop)
    if not shop:
        raise HTTPException(422, "shop number")
    store.set_availability(f"shop:{shop}", s, e)
    return get_availability(request, shop)


@app.get("/api/operator/queue")
def operator_queue(request: Request):
    """The officer's desk inbox: applications waiting to be verified and filed, newest first."""
    _operator_ok(request)
    out = []
    for a in store.list_all(60):
        if a["status"] != "prepared":
            continue
        name = (a["data"].get("full_name") or a["data"].get("visitor_name") or a["data"].get("head_name") or {})
        out.append({"id": a["id"], "scheme": a["scheme"], "scheme_name": SCHEMES[a["scheme"]]["name"]["en"],
                    "name": name.get("value_en") or name.get("value"), "channel": a.get("channel") or "web",
                    "lang": a["lang"], "created": a["created"], "visit_at": a.get("visit_at"),
                    "office": ((store.visit_info(a, "en") or {}).get("office") or {}).get("name_en"),
                    "queue_no": a.get("queue_no")})
    out.sort(key=lambda x: x["visit_at"] or 0)
    return {"waiting": out}


@app.get("/api/operator/applications/{app_id}")
def operator_get(app_id: str, request: Request):
    """Everything the operator needs to file it on the official portal. Aadhaar is last 4 digits only."""
    _operator_ok(request)
    a = store.get(app_id)
    if not a:
        raise HTTPException(404, "not found")
    if not (os.getenv("OPERATOR_TOKEN", "").strip() or os.getenv("ADMIN_TOKEN", "").strip()):
        a = _masked_card(a)
    from .schemes import scheme_docs
    fields = [{"id": f["id"], "type": f["type"], "label": f["label"], "value": (a["data"].get(f["id"]) or {}).get("value"),
               "value_en": (a["data"].get(f["id"]) or {}).get("value_en")} for f in scheme_fields(a["scheme"])]
    docs = [{"id": d["id"], "label": d["label"], "photo": d["id"] in a["docs"] and store.doc_path(a["id"], d["id"]) is not None}
            for d in scheme_docs(a["scheme"])]
    return {"id": a["id"], "scheme": a["scheme"], "scheme_name": SCHEMES[a["scheme"]]["name"], "lang": a["lang"],
            "channel": a.get("channel") or "web", "status": a["status"], "reason": a["reason"],
            "portal_ref": a.get("portal_ref"), "created": a["created"], "consent": bool(a.get("consent_at")),
            "fields": fields, "documents": docs, "visit": store.visit_info(a, "en"),
            "registration": (a["data"].get("registration") or {}).get("value")}


@app.get("/api/operator/applications/{app_id}/docs/{doc_id}")
def operator_doc(app_id: str, doc_id: str, request: Request):
    _operator_ok(request)
    p = store.doc_path(app_id, re.sub(r"\W", "", doc_id))
    if not p:
        raise HTTPException(404, "not found")
    return FileResponse(p, media_type="image/jpeg")


@app.post("/api/operator/applications/{app_id}/submit")
def operator_submit(app_id: str, body: OperatorSubmitIn, request: Request):
    """The operator filed it on the official portal and records the portal's acknowledgement number."""
    _operator_ok(request)
    if not store.set_status(app_id, "submitted", None, body.portal_ref.strip()):
        raise HTTPException(404, "not found")
    log.info("operator submitted %s", app_id)
    return {"ok": True}


@app.post("/api/operator/applications/{app_id}/return")
def operator_return(app_id: str, body: OperatorReturnIn, request: Request):
    _operator_ok(request)
    if not store.set_status(app_id, "rejected", body.reason.strip()):
        raise HTTPException(404, "not found")
    return {"ok": True}


# ------------------------------------------------------------ phone call channel
def _base_url(request: Request) -> str:
    env = os.getenv("PUBLIC_URL", "").strip().rstrip("/")
    if env:
        return env
    proto = request.headers.get("x-forwarded-proto", request.url.scheme)
    host = request.headers.get("x-forwarded-host", request.headers.get("host", request.url.netloc))
    return f"{proto}://{host}"


@app.get("/api/call/live")
def call_live(request: Request):
    """The office's live screen: calls and kiosk sessions in progress (Aadhaar and caller number masked)."""
    _operator_ok(request)
    return {"live": call.live(), "now": time.time()}


@app.post("/api/call/start")
def call_start(body: CallStartIn):
    """In-browser phone simulator: same engine as the real phone line."""
    return call.start(channel="sim" if body.channel != "kiosk" else "kiosk",
                      office=body.office if body.office in offices.BY_ID else None)


@app.post("/api/call/turn")
async def call_turn(body: CallTurnIn, request: Request):
    return await call.turn(body.session, body.text, body.digits, allow_llm=_allow_paid(request))


@app.post("/api/call/twilio/outbound")
def twilio_outbound(body: CallMeIn, request: Request):
    """'Call my phone': test the real phone line on an approved number."""
    if not _allow_paid(request):
        raise HTTPException(429, "too many requests")
    ok, msg = telephony.outbound_call(body.to, _base_url(request))
    if not ok:
        raise HTTPException(400, msg)
    return {"ok": True, "status": msg}


@app.get("/api/call/audio/{key}.wav")
def call_audio(key: str):
    data = telephony.audio(key)
    if not data:
        raise HTTPException(404, "not found")
    return Response(data, media_type="audio/wav")


@app.post("/api/call/twilio/voice")
async def twilio_voice(request: Request):
    form = await request.form()
    reply = call.start(channel="twilio", caller=form.get("From"), key="T" + str(form.get("CallSid", ""))[-30:])
    return Response(await telephony.twiml(reply, _base_url(request)), media_type="application/xml")


@app.post("/api/call/twilio/turn")
async def twilio_turn(request: Request, s: str, m: str = "rec"):
    form = await request.form()
    sess = call.get(s)
    text, digits = "", ""
    if m == "keys":
        digits = str(form.get("Digits", ""))
    elif m == "rec":
        digits = str(form.get("Digits", "")) if str(form.get("Digits", "")) not in ("", "hangup", "#") else ""
        text = await telephony.transcribe_recording(str(form.get("RecordingUrl", "")), sess["lang"] if sess else None)
    reply = await call.turn(s, text, digits, allow_llm=_allow_paid(request))
    return Response(await telephony.twiml(reply, _base_url(request)), media_type="application/xml")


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
