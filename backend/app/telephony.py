"""A real phone number for Sarkari Saathi (Twilio-compatible voice webhook).

Point a phone number's "A call comes in" webhook at  POST /api/call/twilio/voice.
Each turn plays Saathi's voice (Sarvam TTS, cached; falls back to <Say>), accepts
keypad input with <Gather>, then records the caller's answer after a beep.
The recording goes to Sarvam STT, the call engine decides the next question.

Env: TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN (to fetch protected recordings and send SMS),
TWILIO_FROM (number for the SMS), PUBLIC_URL (optional, base URL Twilio can reach).
The same XML works with providers that accept TwiML-style responses (for example Plivo
or Exotel's passthru with small changes); only the webhook field names differ.
"""
from __future__ import annotations

import base64
import hashlib
import logging
import os
import re
from xml.sax.saxutils import escape

import httpx

from . import providers

log = logging.getLogger("saathi.telephony")

_AUDIO: dict[str, bytes] = {}  # sha1 -> wav (in-memory cache of spoken prompts)
_AUDIO_MAX = 400
SAY_VOICES = {"hi": ("hi-IN", "Google.hi-IN-Standard-A"), "te": ("te-IN", "Google.te-IN-Standard-A"),
              "en": ("en-IN", "Google.en-IN-Standard-A")}


def _creds():
    sid, tok = os.getenv("TWILIO_ACCOUNT_SID", "").strip(), os.getenv("TWILIO_AUTH_TOKEN", "").strip()
    return (sid, tok) if sid and tok else None


def configured() -> dict:
    return {"twilio": bool(_creds()), "sms": bool(_creds() and os.getenv("TWILIO_FROM", "").strip()),
            "outbound": bool(_creds() and os.getenv("TWILIO_FROM", "").strip() and _allowlist())}


def _norm(num: str) -> str:
    d = "".join(ch for ch in str(num) if ch.isdigit())
    if len(d) == 10:
        d = "91" + d
    return "+" + d


def _allowlist() -> set[str]:
    """Only these numbers can be called by the 'call my phone' test (env CALL_ALLOWLIST, comma separated).
    Stops anyone from using the demo to ring arbitrary numbers or run up costs."""
    return {_norm(x) for x in os.getenv("CALL_ALLOWLIST", "").split(",") if x.strip()}


def outbound_call(to: str, base: str) -> tuple[bool, str]:
    """Saathi rings a real phone; when answered, the normal phone conversation starts."""
    creds, sender = _creds(), os.getenv("TWILIO_FROM", "").strip()
    if not creds or not sender:
        return False, "phone line not configured"
    num = _norm(to)
    if num not in _allowlist():
        return False, "number not on the test list"
    try:
        r = httpx.post(f"https://api.twilio.com/2010-04-01/Accounts/{creds[0]}/Calls.json", auth=creds, timeout=15,
                       data={"To": num, "From": sender, "Url": f"{base}/api/call/twilio/voice", "Method": "POST"})
        if r.status_code in (200, 201):
            return True, "calling"
        log.warning("outbound call failed: %s %s", r.status_code, r.text[:200])
        return False, f"provider said {r.status_code}"
    except Exception as e:
        log.warning("outbound call error: %s", e)
        return False, "could not reach the phone provider"


def audio(key: str) -> bytes | None:
    return _AUDIO.get(key)


async def speech_url(text: str, lang: str, base: str) -> str | None:
    """Synthesize once with Sarvam, cache, and return a URL Twilio can <Play>."""
    key = hashlib.sha1(f"{lang}|{text}".encode()).hexdigest()
    if key not in _AUDIO:
        b64 = await providers.sarvam_tts(text, lang)
        if not providers.b64_ok(b64):
            return None
        if len(_AUDIO) >= _AUDIO_MAX:
            _AUDIO.pop(next(iter(_AUDIO)))
        _AUDIO[key] = base64.b64decode(b64)
    return f"{base}/api/call/audio/{key}.wav"


async def _speak_xml(text: str, lang: str, base: str) -> str:
    url = await speech_url(text, lang, base) if providers.status()["sarvam"] else None
    if url:
        return f"<Play>{escape(url)}</Play>"
    code, voice = SAY_VOICES.get(lang, SAY_VOICES["hi"])
    return f'<Say language="{code}" voice="{voice}">{escape(text)}</Say>'


def _segments(text: str) -> list[tuple[str, str]]:
    """Split the multilingual menu so each sentence is spoken in its own language's voice."""
    out: list[tuple[str, str]] = []
    for part in re.split(r"(?<=[.?!।])\s+", text):
        if not part:
            continue
        lang = "te" if re.search(r"[\u0C00-\u0C7F]", part) else "hi" if re.search(r"[\u0900-\u097F]", part) else "en"
        if out and out[-1][0] == lang:
            out[-1] = (lang, out[-1][1] + " " + part)
        else:
            out.append((lang, part))
    return out


async def twiml(reply: dict, base: str) -> str:
    """Turn one engine reply into TwiML."""
    lang = reply.get("lang") or "hi"
    if reply.get("phase") == "lang":
        speak = "".join([await _speak_xml(t, l, base) for l, t in _segments(reply["say"])])
    else:
        speak = await _speak_xml(reply["say"], lang, base)
    if reply.get("end"):
        return f'<?xml version="1.0" encoding="UTF-8"?><Response>{speak}<Hangup/></Response>'
    sid = escape(reply["session"])
    action = escape(f"{base}/api/call/twilio/turn?s={reply['session']}")
    exp = reply.get("expect")
    # Keypad first (barge-in on the prompt), then record speech after a beep.
    if exp == "number":
        gather = f'<Gather input="dtmf" finishOnKey="#" timeout="3" action="{action}&amp;m=keys" method="POST">{speak}</Gather>'
        rec_len, silence = 40, 5  # people pause between digit groups: "98765 ... 43210"
    elif exp in ("yesno", "lang"):
        gather = f'<Gather input="dtmf" numDigits="1" timeout="1" action="{action}&amp;m=keys" method="POST">{speak}</Gather>'
        rec_len, silence = 8, 2
    else:
        gather = f'<Gather input="dtmf" numDigits="1" timeout="1" action="{action}&amp;m=keys" method="POST">{speak}</Gather>'
        rec_len, silence = 20, 3
    record = (f'<Record action="{action}&amp;m=rec" method="POST" maxLength="{rec_len}" timeout="{silence}" '
              f'playBeep="true" finishOnKey="#" trim="trim-silence"/>')
    # If nothing at all was recorded, Twilio continues here: count it as silence.
    fallback = f'<Redirect method="POST">{action}&amp;m=silence</Redirect>'
    log.debug("twiml session=%s expect=%s", sid, exp)
    return f'<?xml version="1.0" encoding="UTF-8"?><Response>{gather}{record}{fallback}</Response>'


async def transcribe_recording(url: str, lang: str | None) -> str:
    """Download a call recording and transcribe it with Sarvam. Empty string on any failure."""
    if not url or not providers.status()["sarvam"]:
        return ""
    try:
        auth = _creds()
        async with httpx.AsyncClient(timeout=httpx.Timeout(20.0, connect=5.0), follow_redirects=True) as c:
            r = await c.get(url if url.endswith(".wav") else url + ".wav", auth=auth)
        if r.status_code != 200 or len(r.content) < 800:
            return ""
        res = await providers.sarvam_stt(r.content, "call.wav", lang, mime="audio/wav")
        return (res or {}).get("transcript", "")
    except Exception as e:
        log.warning("recording fetch failed: %s", e)
        return ""


def send_sms(to: str, body: str) -> bool:
    creds, sender = _creds(), os.getenv("TWILIO_FROM", "").strip()
    if not creds or not sender or not to:
        return False
    try:
        r = httpx.post(f"https://api.twilio.com/2010-04-01/Accounts/{creds[0]}/Messages.json",
                       auth=creds, data={"To": to, "From": sender, "Body": body}, timeout=10)
        return r.status_code in (200, 201)
    except Exception as e:
        log.warning("sms failed: %s", e)
        return False
