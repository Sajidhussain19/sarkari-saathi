"""Phone-call channel: the whole application by voice on any phone, no screen needed.

A small state machine, one caller turn at a time. Text in, text out, so the same
engine drives a real phone line (Twilio-compatible webhook in telephony.py) and
the in-browser phone simulator. Every answer also works from the keypad:
1 = yes, 2 = no, digits + # for numbers, 0 = hear again, * = go back.
"""
from __future__ import annotations

import logging
import re
import secrets
import time

from . import extract, nlu, store
from .call_text import ERRORS, MENU, spoken, spoken_id, t
from .schemes import FIELD_BY_ID, FLOWS, MENU_BY_KEY, SCHEMES, SERVICE_MENU, scheme_docs

log = logging.getLogger("saathi.call")

SESSIONS: dict[str, dict] = {}
TTL = 2 * 3600
MAX_SILENCE = 3
NUMERIC = ("phone", "aadhaar", "account", "age", "shop", "card", "id")
_TE = re.compile(r"[ఀ-౿]")
_DEVA = re.compile(r"[ऀ-ॿ]")
# "Where is my application?" in the caller's words.
_STATUS_WORDS = ("status", "my application", "check application", "token", "स्थिति", "स्टेटस", "कहाँ तक", "कहां तक",
                 "मेरा आवेदन", "टोकन", "స్థితి", "స్టేటస్", "నా దరఖాస్తు", "టోకెన్", "ఎక్కడ వరకు")


# What the engine checked for each kind of answer, shown in the "under the hood" view.
_CHECKS = {
    "name": [("bad_name", "letters only, fillers like 'my name is' removed")],
    "text": [("empty", "not empty, fillers removed")],
    "age": [("bad_age", "number 18-120"), ("below_min_age", "meets the scheme's minimum age")],
    "phone": [("bad_phone", "10 digits, starts with 6-9")],
    "aadhaar": [("bad_aadhaar_start", "does not start with 0 or 1"), ("bad_aadhaar", "12 digits"),
                ("bad_aadhaar_check", "Verhoeff check digit"), (None, "only last 4 digits will be stored")],
    "account": [("bad_account", "9-18 digits")],
    "shop": [("bad_shop", "shop number: digits")],
    "card": [("bad_card", "ration card number: digits")],
    "id": [("bad_id", "ID number: digits")],
    "ifsc": [("bad_ifsc", "4 letters + 0 + 6 characters")],
    "date": [("bad_date", "real calendar date, not in the future")],
}


def _trace(heard: str, **kw) -> dict:
    return {"heard": heard, **kw}


def _cleanup():
    now = time.time()
    for k in [k for k, v in SESSIONS.items() if now - v["touched"] > TTL]:
        SESSIONS.pop(k, None)


def _event(s, etype, **kw):
    try:
        store.add_event(s["id"], etype, s["lang"], s["scheme"], kw.get("field"), kw.get("detail"), kw.get("ms"))
    except Exception:  # metrics must never break a call
        pass


def start(channel: str = "sim", caller: str | None = None, key: str | None = None, office: str | None = None) -> dict:
    _cleanup()
    sid = key or ("C" + secrets.token_hex(8))
    s = {
        "id": sid, "channel": channel, "caller": caller, "lang": None, "phase": "lang", "scheme": None,
        "elig": 0, "field": 0, "sub": "ask", "pending": None, "data": {}, "silence": 0, "failures": 0,
        "started": time.time(), "touched": time.time(), "app_id": None, "last": MENU, "log": [], "office": office,
    }
    SESSIONS[sid] = s
    return _reply(s, MENU)


def get(sid: str) -> dict | None:
    return SESSIONS.get(sid)


# ------------------------------------------------------------------ helpers
def _flow(s):
    return FLOWS[s["scheme"]]


def _fields(s):
    return [FIELD_BY_ID[i] for i in _flow(s)["fields"]]


def _expect(s) -> str:
    p = s["phase"]
    if p == "lang":
        return "lang"
    if p in ("confirmScheme", "isNew", "elig", "offerOldAge", "consent") or (p == "field" and s["sub"] == "confirm"):
        return "yesno"
    if p == "status":
        return "number"
    if p == "field" and _fields(s)[s["field"]]["type"] in NUMERIC:
        return "number"
    return "speech"


def _k(s, key: str) -> str:
    """Kiosk wording where it differs from the phone (touch instead of keys)."""
    alt = {"welcome": "welcomeKiosk", "yesKeys": "yesTouch", "numKeys": "numTouch"}.get(key)
    return t(alt if (alt and s["channel"] == "kiosk") else key, s["lang"])


def _question(s) -> str:
    """The current question, with the keypad hint that fits it."""
    L, p = s["lang"], s["phase"]
    if p == "lang":
        return MENU
    if p == "intent":
        return t("intentUnknown", L) if s["failures"] else _k(s, "welcome")
    if p == "confirmScheme":
        return f'{t("confirmScheme", L, s=SCHEMES[s["scheme"]]["name"][L])} {_k(s, "yesKeys")}'
    if p == "elig":
        return f'{_flow(s)["eligibility"][s["elig"]]["q"][L]} {_k(s, "yesKeys") if s["elig"] == 0 else ""}'.strip()
    if p == "offerOldAge":
        return t("offerOldAge", L)
    if p == "isNew":
        return f'{t("isNew", L)} {_k(s, "yesKeys")}'
    if p == "consent" and s.get("existing"):
        return f'{t("consentExisting", L)} {_k(s, "yesKeys")}'
    if p == "consent":
        own = (_flow(s).get("consent") or {}).get(L)
        return f'{own or t("consent", L)} {_k(s, "yesKeys")}'
    if p == "status":
        return f'{t("statusAsk", L)} {_k(s, "numKeys")}'
    if p == "field":
        f = _fields(s)[s["field"]]
        if s["sub"] == "confirm":
            return t("youSaid", L, v=spoken(f["type"], s["pending"]["value"], L))
        hint = _k(s, "numKeys") if f["type"] in NUMERIC else ""
        return f'{f["q"][L]} {hint}'.strip()
    return ""


def _reply(s, say: str, end: bool = False) -> dict:
    s["last"] = say
    s["touched"] = time.time()
    s["log"].append({"who": "saathi", "text": say})
    if end:
        s["ended"] = True
    out = {
        "session": s["id"], "say": say, "lang": s["lang"] or "hi", "expect": "none" if end else _expect(s),
        "end": end, "phase": s["phase"], "app_id": s["app_id"],
    }
    if s["phase"] == "intent" and not end:
        L = s["lang"] or "en"
        out["menu"] = [{"key": m["key"], "id": m["id"], "icon": m["icon"], "name": SCHEMES[m["id"]]["name"].get(L)} for m in SERVICE_MENU]
    if s.get("trace"):
        out["trace"] = s.pop("trace")
        s["last_trace"] = out["trace"]  # already masked; feeds the live view
    if s["phase"] == "field" and not end:
        f = _fields(s)[s["field"]]
        out["field"] = {"id": f["id"], "type": f["type"], "label": f["label"].get(s["lang"] or "en"), "sub": s["sub"],
                        "index": s["field"], "total": len(_fields(s))}
        if s["sub"] == "confirm":
            v = s["pending"]["value"]
            # Screens show only the last 4 Aadhaar digits; the full number is only read aloud for the person to confirm.
            out["field"]["heard"] = (spoken(f["type"], v, s["lang"]) if f["type"] == "date"
                                     else f"XXXX XXXX {str(v)[-4:]}" if f["type"] == "aadhaar" else v)
    if s["scheme"]:
        L = s["lang"] or "en"
        out["scheme"] = SCHEMES[s["scheme"]]["name"].get(L)
        out["filled"] = [
            {"label": f["label"].get(L), "value": _display(f["type"], s["data"][f["id"]]["value"], L)}
            for f in _fields(s) if f["id"] in s["data"]
        ]
    return out


def _display(ftype: str, value, lang: str) -> str:
    """What a screen shows for a saved answer (Aadhaar masked even on the kiosk screen)."""
    v = str(value)
    if ftype == "card":
        return "XXXX " + v[-4:] if len(v) > 4 else "XXXX"
    if ftype == "aadhaar":
        return f"XXXX XXXX {v[-4:]}"
    if ftype == "date":
        return spoken("date", v, lang)
    return v


def _go(s, preface: str = "", **patch) -> dict:
    s.update(patch)
    s["failures"] = 0 if "failures" not in patch else patch["failures"]
    q = _question(s)
    return _reply(s, f"{preface} {q}".strip())


def _pick_lang(text: str, digits: str) -> str | None:
    if digits[:1] in ("1", "2", "3"):
        return {"1": "hi", "2": "te", "3": "en"}[digits[:1]]
    low = text.lower()
    if "telugu" in low or "తెలుగు" in text or _TE.search(text):
        return "te"
    if "hindi" in low or "हिंदी" in text or "हिन्दी" in text or _DEVA.search(text):
        return "hi"
    if "english" in low or "इंग्लिश" in text or "ఇంగ్లీష్" in text:
        return "en"
    nums = extract.digits_from_speech(text)
    if nums[:1] in ("1", "2", "3"):
        return {"1": "hi", "2": "te", "3": "en"}[nums[:1]]
    return None


def _yes_no(text: str, digits: str) -> bool | None:
    if digits[:1] == "1":
        return True
    if digits[:1] == "2":
        return False
    return extract.parse_yes_no(text)


def _ms(s) -> int:
    return int((time.perf_counter() - s.get("t0", time.perf_counter())) * 1000)


def _repeat(s) -> str:
    """'Hear again' repeats the current question, not an error message."""
    return _question(s) if s["phase"] not in ("lang", "done") else s["last"]


def _back(s) -> dict:
    p = s["phase"]
    if p == "field" and s["sub"] == "confirm":
        return _go(s, sub="ask", pending=None)
    if p == "field" and s["field"] > 0:
        return _go(s, field=s["field"] - 1, sub="ask", pending=None)
    if p == "field":
        return _go(s, phase="consent")
    if p == "consent":
        if not _flow(s)["eligibility"]:
            return _go(s, phase="confirmScheme")
        if s.get("existing"):
            return _go(s, phase="isNew", existing=False)
        return _go(s, phase="elig", elig=len(_flow(s)["eligibility"]) - 1)
    if p == "elig" and s["elig"] > 0:
        return _go(s, elig=s["elig"] - 1)
    if p == "elig":
        return _go(s, phase="isNew")
    if p in ("elig", "confirmScheme", "offerOldAge", "status", "isNew"):
        return _go(s, phase="intent", scheme=None)
    return _reply(s, s["last"])


# ------------------------------------------------------------------ the turn
async def turn(sid: str, text: str = "", digits: str = "", allow_llm: bool = True) -> dict:
    s = SESSIONS.get(sid)
    if not s:
        return {"session": sid, "say": t("error", "hi"), "lang": "hi", "expect": "none", "end": True, "phase": "gone"}
    text = extract.normalize(text or "")
    digits = re.sub(r"[^0-9*#]", "", digits or "")
    s["t0"] = time.perf_counter()
    if text or digits:
        s["log"].append({"who": "caller", "text": text or f"[keys {digits}]"})
    L = s["lang"]

    # Keypad commands work everywhere: 0 (or 0#) = hear again, * = go back.
    if digits.startswith("*"):
        return _back(s)
    digits = digits.rstrip("#")
    if digits == "0" and s["phase"] != "lang":
        return _reply(s, _repeat(s))

    # Silence: ask again, then end the call politely.
    if not text and not digits:
        s["silence"] += 1
        if s["silence"] >= MAX_SILENCE:
            return _reply(s, t("goodbyeSilent", L or "hi") if L else MENU, end=bool(L))
        return _reply(s, f'{t("notHeard", L) if L else ""} {_question(s)}'.strip())
    s["silence"] = 0

    if s["phase"] == "lang":
        lang = _pick_lang(text, digits)
        if not lang:
            return _reply(s, MENU)
        s["lang"] = lang
        _event(s, "start")
        return _go(s, phase="intent")

    cmd = extract.detect_command(text) if text else None
    if cmd == "repeat":
        return _reply(s, _repeat(s))
    if cmd == "back":
        return _back(s)

    p = s["phase"]
    if p == "intent" and _wants_status(text, digits):
        s["trace"] = _trace(text or f"key {digits}", step="intent", value="check status",
                            source="keypad" if digits else "rules", ms=_ms(s))
        return _go(s, phase="status")
    if p == "status":
        return _status_answer(s, text, digits)
    if p == "intent":
        picked = _menu_pick(text, digits)
        if picked:  # chosen from the menu: say the service's name, then straight to its questions
            s["trace"] = _trace(text or f"key {digits}", step="menu", value=SCHEMES[picked]["name"]["en"],
                                source="keypad" if digits else "rules", ms=_ms(s))
            return _start_scheme(s, picked)
        if cmd == "help":
            return _reply(s, t("intentUnknown", L))
        res = await nlu.understand("intent", text, allow_llm=allow_llm)
        s["trace"] = _trace(text, step="intent", value=res.get("scheme") or "not recognised", source=res.get("source"),
                            confidence=round(float(res.get("confidence") or 0), 2), ms=_ms(s))
        if not res.get("scheme"):
            s["failures"] += 1
            return _reply(s, t("intentUnknown", L))
        if res["scheme"] not in FLOWS:
            return _reply(s, t("comingSoon", L, s=SCHEMES[res["scheme"]]["name"][L]))
        return _go(s, phase="confirmScheme", scheme=res["scheme"])

    if p == "field" and s["sub"] == "ask":
        return await _field_answer(s, text, digits, cmd, allow_llm)

    if p == "field" and s["sub"] == "confirm":
        ans = _yes_no(text, digits)
        f = _fields(s)[s["field"]]
        s["trace"] = _trace(text or f"key {digits}", step="confirm", value={True: "yes", False: "no", None: "new answer"}[ans],
                            source="keypad" if digits else "rules", ms=_ms(s))
        if ans is True:
            s["data"][f["id"]] = s["pending"]
            _event(s, "field_ok", field=f["id"])
            if s["field"] + 1 < len(_fields(s)):
                return _go(s, field=s["field"] + 1, sub="ask", pending=None)
            return await _finish(s, allow_llm)
        if ans is False and text and extract.is_correction(text):
            s["sub"] = "ask"  # "no, it is sixty two" -> take the new answer straight away
            return await _field_answer(s, text, "", None, allow_llm)
        if ans is False:
            return _go(s, t("askAgain", L), sub="ask", pending=None)
        # Neither yes nor no: treat it as a corrected answer.
        s["sub"] = "ask"
        return await _field_answer(s, text, digits, cmd, allow_llm)

    # yes / no phases
    ans = _yes_no(text, digits)
    s["trace"] = _trace(text or f"key {digits}", step="yes/no", value={True: "yes", False: "no", None: "unclear"}[ans],
                        source="keypad" if digits else "rules", ms=_ms(s))
    if cmd == "help" or ans is None:
        return _reply(s, f'{t("sayYesNo", L)} {_question(s)}')
    if p == "confirmScheme":
        if ans:
            _event(s, "scheme")
            if not _flow(s)["eligibility"]:  # ration pickup: nothing to check, straight to the four questions
                return _go(s, phase="consent")
            return _go(s, phase="isNew")
        return _go(s, phase="intent", scheme=None)
    if p == "isNew":
        if ans:  # first time: check eligibility before taking details
            s["existing"] = False
            return _go(s, t("eligIntro", L), phase="elig", elig=0)
        _event(s, "existing")
        return _go(s, phase="consent", existing=True)
    if p == "elig":
        q = _flow(s)["eligibility"][s["elig"]]
        if not ans:
            _event(s, "ineligible", detail=q["id"])
            if s["scheme"] == "widow_pension":
                return _go(s, q["fail"][L], phase="offerOldAge")
            return _reply(s, f'{q["fail"][L]} {t("eligFail", L)}', end=True)
        if s["elig"] + 1 < len(_flow(s)["eligibility"]):
            return _go(s, elig=s["elig"] + 1)
        _event(s, "eligible")
        return _go(s, phase="consent")
    if p == "offerOldAge":
        if ans:
            _event(s, "scheme")
            return _go(s, t("eligIntro", L), phase="elig", scheme="old_age_pension", elig=0)
        return _reply(s, t("eligFail", L), end=True)
    if p == "consent":
        if ans:
            s["consent_at"] = time.time()
            return _go(s, t("firstField", L), phase="field", field=0, sub="ask")
        return _reply(s, t("consentNo", L), end=True)
    return _reply(s, s["last"])


async def _field_answer(s, text: str, digits: str, cmd: str | None, allow_llm: bool) -> dict:
    L = s["lang"]
    f = _fields(s)[s["field"]]
    if cmd == "help":
        _event(s, "help", field=f["id"])
        return _reply(s, f'{f["help"][L]} {_question(s)}')
    said = digits if digits else text
    res = await nlu.understand("field", said, f["id"], allow_llm=allow_llm)
    r = res["field"]
    err = r["error"]
    if not err and f["type"] == "age" and int(r["value"]) < _flow(s)["min_age"]:
        err = "below_min_age"
    checks, failed = [], False
    for code, label in _CHECKS.get(f["type"], []):
        if failed:
            break
        ok = code is None or code != err
        failed = not ok
        checks.append({"check": label.replace("the scheme's minimum age", f"scheme minimum {_flow(s)['min_age']}"), "ok": ok})
    shown = r.get("value")
    if f["type"] == "aadhaar" and shown:  # never echo a full Aadhaar number, even to the trace view
        shown = f"XXXX XXXX {str(shown)[-4:]}"
        said = "(Aadhaar, masked)"
    if f["type"] == "card":
        said = "(card, masked)"
        shown = _display("card", shown, s["lang"]) if shown else None
    s["trace"] = _trace(said if not digits else ("keys (masked)" if f["type"] in ("aadhaar", "card") else f"keys {digits}"),
                        step=f["label"]["en"], value=shown,
                        value_en=None if f["type"] == "card" else r.get("value_en"), source="keypad + rules" if digits else r.get("source"),
                        checks=checks, error=err, ms=_ms(s))
    if err:
        _event(s, "field_error", field=f["id"], detail=err)
        s["failures"] += 1
        hint = f' {_k(s, "numKeys")}' if f["type"] in NUMERIC and s["failures"] >= 2 else ""
        return _reply(s, f'{ERRORS.get(err, ERRORS["empty"])[L]}{hint}')
    s["sub"] = "confirm"
    s["pending"] = {"value": r["value"], "value_en": r.get("value_en")}
    return _reply(s, _question(s))


def _menu_pick(text: str, digits: str) -> str | None:
    """Menu choice by key (1-4) or by saying just the number ('one', 'ఒకటి')."""
    if digits:
        return MENU_BY_KEY.get(digits[:1])
    nums = extract.digits_from_speech(text)
    words = extract._tokens(text)
    if len(nums) == 1 and len(words) <= 2:
        return MENU_BY_KEY.get(nums)
    return None


def _start_scheme(s, scheme: str) -> dict:
    L = s["lang"]
    _event(s, "scheme")
    s["scheme"] = scheme
    name = t("chosen", L, s=SCHEMES[scheme]["name"][L])
    if not FLOWS[scheme]["eligibility"]:
        return _go(s, name, phase="consent")
    return _go(s, name, phase="isNew")


def _wants_status(text: str, digits: str) -> bool:
    if digits[:1] == "9":
        return True
    low = text.lower()
    return any(w in low for w in _STATUS_WORDS)


def _status_answer(s, text: str, digits: str) -> dict:
    """Read out where an application has reached, from its token number."""
    L = s["lang"]
    nums = digits or extract.digits_from_speech(text)
    app = store.get(f"SS-{nums[:4]}-{nums[4:8]}") if len(nums) == 8 else None
    s["trace"] = _trace(text or f"keys {digits}", step="token", value=f"SS-{nums[:4]}-{nums[4:8]}" if len(nums) == 8 else nums,
                        source="keypad" if digits else "rules",
                        checks=[{"check": "8 digits", "ok": len(nums) == 8}, {"check": "token exists", "ok": bool(app)}], ms=_ms(s))
    if not app:
        s["failures"] += 1
        if s["failures"] >= 3:
            return _reply(s, t("statusGiveUp", L), end=True)
        return _reply(s, f'{t("statusNotFound", L)} {_k(s, "numKeys")}')
    _event(s, "status_check", detail=app["status"])
    name = app["data"].get("full_name") or {}
    name = (name.get("value") if L != "en" else (name.get("value_en") or name.get("value"))) or ""
    s["checked"] = {"id": app["id"], "status": app["status"]}
    say = t(f'status_{app["status"]}', L, name=name, scheme=SCHEMES[app["scheme"]]["name"][L], id=spoken_id(app["id"]),
            reason=app.get("reason") or "")
    v = store.visit_info(app, L) if app["status"] == "prepared" else None
    if v and v.get("queue_no"):
        say = t("rationStatus", L, q=v["queue_no"], shop=v["office"]["name"], when=v["when"])
    elif v:
        say += " " + t("visit", L, office=v["office"]["name"], when=v["when"])
    return _reply(s, " ".join(say.split()), end=True)


# ------------------------------------------------------------------ live view
_PHASE_EN = {"lang": "Choosing language", "intent": "Saying what they need", "confirmScheme": "Confirming the scheme",
             "elig": "Eligibility check", "isNew": "New or existing?", "offerOldAge": "Offered old-age pension", "consent": "Consent",
             "field": "Filling the form", "status": "Checking an application", "done": "Done"}


def _mask_caller(c: str | None) -> str | None:
    d = re.sub(r"\D", "", c or "")
    return f"•••• {d[-4:]}" if len(d) >= 4 else None


def live(window: int = 600) -> list[dict]:
    """Calls and kiosk sessions happening now, for the office's live screen. Aadhaar masked, caller masked."""
    now, out = time.time(), []
    for s in sorted(SESSIONS.values(), key=lambda v: v["touched"], reverse=True):
        if now - s["touched"] > window or (s["phase"] == "lang" and now - s["touched"] > 90):
            continue
        L = s["lang"] or "en"
        item = {
            "id": s["id"][-6:], "channel": s["channel"], "lang": s["lang"], "phase": s["phase"],
            "phase_en": _PHASE_EN.get(s["phase"], s["phase"]), "caller": _mask_caller(s.get("caller")),
            "started": s["started"], "touched": s["touched"], "ended": bool(s.get("ended")), "app_id": s["app_id"],
            "checked": s.get("checked"), "visit": s.get("visit"), "heard": None, "current": None, "filled": [], "total": 0,
        }
        tr = s.get("last_trace")
        if tr:
            item["heard"] = {"text": tr.get("heard"), "value": tr.get("value"), "source": tr.get("source"),
                             "error": tr.get("error"), "ms": tr.get("ms")}
        if s["scheme"]:
            fields = _fields(s)
            item["scheme"] = SCHEMES[s["scheme"]]["name"]["en"]
            item["scheme_local"] = SCHEMES[s["scheme"]]["name"].get(L)
            item["total"] = len(fields)
            for f in fields:
                if f["id"] in s["data"]:
                    d = s["data"][f["id"]]
                    item["filled"].append({"label": f["label"]["en"], "label_local": f["label"].get(L), "icon": f.get("icon"),
                                           "value": _display(f["type"], d["value"], L),
                                           "value_en": None if f["type"] in ("aadhaar", "card") else d.get("value_en")})
            if s["phase"] == "field" and not s.get("ended"):
                f = fields[s["field"]]
                pend = s["pending"]["value"] if s["sub"] == "confirm" and s.get("pending") else None
                item["current"] = {"label": f["label"]["en"], "label_local": f["label"].get(L), "icon": f.get("icon"),
                                   "sub": s["sub"], "index": s["field"],
                                   "pending": _display(f["type"], pend, L) if pend is not None else None}
        out.append(item)
    return out[:8]


async def _finish(s, allow_llm: bool = True) -> dict:
    L = s["lang"]
    docs = ", ".join(d["label"][L] for d in scheme_docs(s["scheme"]))
    if allow_llm:
        s["data"] = await nlu.add_english_spellings(s["data"], {f["id"]: f["type"] for f in _fields(s)})
    channel = "kiosk" if s["channel"] == "kiosk" else "phone"
    if FLOWS[s["scheme"]]["eligibility"]:
        s["data"]["registration"] = {"value": "existing" if s.get("existing") else "new", "value_en": None}
    app_id = store.create(L, s["scheme"], s["data"], [], channel=channel, consent=bool(s.get("consent_at")),
                          office_id=s.get("office"))
    s["app_id"] = app_id
    visit = store.visit_info(store.get(app_id), L)
    s["visit"] = visit
    _event(s, "submitted", ms=int((time.time() - s["started"]) * 1000))
    sms_ok = False
    if s.get("caller") and s["channel"] == "twilio":
        from . import telephony  # optional; only for a real phone line
        sms = t("sms", L, scheme=SCHEMES[s["scheme"]]["name"][L], id=app_id)
        if visit and visit.get("full"):
            sms = t("rationFull", L, shop=visit["office"]["name"], window=visit.get("window", ""), id=app_id)
        elif visit and visit.get("queue_no"):
            sms = t("rationSms", L, q=visit["queue_no"], shop=visit["office"]["name"], when=visit["when"], id=app_id)
        elif visit:
            sms += " " + t("visit", L, office=visit["office"]["name"], when=visit["when"])
        sms_ok = telephony.send_sms(s["caller"], sms)
        if sms_ok:
            store.usage("sms", 1, L, s["id"])
    if channel == "phone" and s["channel"] == "twilio":
        store.usage("call_sec", time.time() - s["started"], L, s["id"])  # real phone line minutes
    s["phase"] = "done"
    log.info("call %s finished app=%s channel=%s", s["id"], app_id, s["channel"])
    if visit and visit.get("full"):
        say = t("rationFull", L, shop=visit["office"]["name"], window=visit.get("window", ""), id=spoken_id(app_id))
    elif visit and visit.get("queue_no"):
        say = t("rationDone", L, q=visit["queue_no"], shop=visit["office"]["name"], when=visit["when"], id=spoken_id(app_id))
    elif channel == "kiosk":
        say = t("doneKiosk", L, id=spoken_id(app_id), list=docs)
        if visit:
            say += " " + t("visitKiosk", L, when=visit["when"])
    else:
        come = t("visit", L, office=visit["office"]["name"], when=visit["when"]) if visit else ""
        say = f'{t("docs", L, list=docs)} {come} {t("done", L, id=spoken_id(app_id), sms=t("smsSent", L) if sms_ok else "")}'
    out = _reply(s, " ".join(say.split()), end=True)
    out["docs"] = [d["label"][L] for d in scheme_docs(s["scheme"])]
    out["visit"] = visit
    return out
