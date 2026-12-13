"""Optional cloud providers. Every function fails safe: on a missing key,
timeout or bad response it returns None and the caller falls back to the
free path (browser speech, rule-based parsing)."""
from __future__ import annotations

import base64
import json
import logging
import os

import httpx

log = logging.getLogger("saathi.providers")

SARVAM_URL = "https://api.sarvam.ai"
OPENAI_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
TIMEOUT = httpx.Timeout(20.0, connect=5.0)

LANG_CODES = {"hi": "hi-IN", "te": "te-IN", "en": "en-IN"}


def _key(name: str) -> str | None:
    v = os.getenv(name, "").strip()
    return v if v and not v.startswith("your_") else None


def status() -> dict:
    return {"sarvam": bool(_key("SARVAM_API_KEY")), "openai": bool(_key("OPENAI_API_KEY"))}


# ----------------------------------------------------------------- Sarvam
async def sarvam_stt(audio: bytes, filename: str, lang: str | None, mime: str = "audio/webm") -> dict | None:
    key = _key("SARVAM_API_KEY")
    if not key:
        return None
    data = {
        "model": os.getenv("SARVAM_STT_MODEL", "saaras:v4"),
        "mode": os.getenv("SARVAM_STT_MODE", "codemix"),
        "language_code": LANG_CODES.get(lang or "", "unknown"),
    }
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as c:
            r = await c.post(
                f"{SARVAM_URL}/speech-to-text",
                headers={"api-subscription-key": key},
                data=data,
                files={"file": (filename, audio, mime)},
            )
        if r.status_code != 200:
            log.warning("sarvam stt %s: %s", r.status_code, r.text[:200])
            return None
        j = r.json()
        detected = (j.get("language_code") or "").split("-")[0] or lang
        _meter("stt_sec", _audio_seconds(audio, mime), lang)
        return {"transcript": j.get("transcript", ""), "lang": detected}
    except Exception as e:  # network, json
        log.warning("sarvam stt failed: %s", e)
        return None


async def sarvam_tts(text: str, lang: str) -> str | None:
    """Returns base64 WAV or None."""
    key = _key("SARVAM_API_KEY")
    if not key:
        return None
    body = {
        "text": text[:2400],
        "language_code": LANG_CODES.get(lang, "hi-IN"),
        "model": os.getenv("SARVAM_TTS_MODEL", "bulbul:v3"),
        "speaker": os.getenv("SARVAM_TTS_SPEAKER", "ritu"),
        "pace": float(os.getenv("SARVAM_TTS_PACE", "0.9")),
    }
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as c:
            r = await c.post(f"{SARVAM_URL}/text-to-speech", headers={"api-subscription-key": key}, json=body)
        if r.status_code != 200:
            log.warning("sarvam tts %s: %s", r.status_code, r.text[:200])
            return None
        audios = r.json().get("audios") or []
        _meter("tts_chars", len(body["text"]), lang)  # billed per character synthesised (cache misses only)
        return audios[0] if audios else None
    except Exception as e:
        log.warning("sarvam tts failed: %s", e)
        return None


# ----------------------------------------------------------------- OpenAI
_SYSTEM = (
    "You extract one form field from what an Indian applicant said aloud. Speech may be Hindi, Telugu, "
    "English or a mix, in any script, and may contain filler words. Reply with JSON only: "
    '{"value": <normalised value or null>, "value_en": <same value in English/Latin script or null>}. '
    "Rules by type: name/text -> just the name or place, no filler words, keep the original script in value; "
    "age -> integer as string; date -> YYYY-MM-DD; phone -> 10 digits; aadhaar -> 12 digits; "
    "account -> digits only; ifsc -> 11 uppercase characters (5th is zero). "
    "Number words in any language become digits. Never invent missing digits; return null if unsure."
)


async def openai_extract(ftype: str, label: str, text: str) -> dict | None:
    key = _key("OPENAI_API_KEY")
    if not key:
        return None
    body = {
        "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": _SYSTEM},
            {"role": "user", "content": json.dumps({"field": label, "type": ftype, "speech": text}, ensure_ascii=False)},
        ],
    }
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as c:
            r = await c.post(f"{OPENAI_URL}/chat/completions", headers={"Authorization": f"Bearer {key}"}, json=body)
        if r.status_code != 200:
            log.warning("openai %s: %s", r.status_code, r.text[:200])
            return None
        j = json.loads(_llm_content(r.json()))
        v = j.get("value")
        return {"value": None if v is None else str(v).strip(), "value_en": j.get("value_en")}
    except Exception as e:
        log.warning("openai failed: %s", e)
        return None


async def openai_intent(text: str, schemes: list[str]) -> dict | None:
    key = _key("OPENAI_API_KEY")
    if not key:
        return None
    body = {
        "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": (
                "Map an Indian citizen's spoken request (Hindi/Telugu/English/mixed) to one government scheme id from "
                f"this list: {schemes}, or null. Reply JSON only: "
                '{"scheme": <id or null>, "confidence": <0..1>}')},
            {"role": "user", "content": text},
        ],
    }
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as c:
            r = await c.post(f"{OPENAI_URL}/chat/completions", headers={"Authorization": f"Bearer {key}"}, json=body)
        if r.status_code != 200:
            return None
        j = json.loads(_llm_content(r.json()))
        if j.get("scheme") not in schemes:
            j["scheme"] = None
        return {"scheme": j.get("scheme"), "confidence": float(j.get("confidence") or 0)}
    except Exception as e:
        log.warning("openai intent failed: %s", e)
        return None


async def openai_transliterate(values: dict[str, str]) -> dict[str, str]:
    """Names and places in Devanagari/Telugu -> how they are usually spelled in English, for the portal."""
    key = _key("OPENAI_API_KEY")
    if not key or not values:
        return {}
    body = {
        "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": (
                "Transliterate Indian personal names and place names into the usual English (Latin) spelling used on "
                "Indian government records, e.g. कमला देवी -> Kamla Devi, లక్ష్మి -> Lakshmi, నల్గొండ -> Nalgonda. "
                "Do not translate meanings. Reply JSON only with the same keys.")},
            {"role": "user", "content": json.dumps(values, ensure_ascii=False)},
        ],
    }
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as c:
            r = await c.post(f"{OPENAI_URL}/chat/completions", headers={"Authorization": f"Bearer {key}"}, json=body)
        if r.status_code != 200:
            return {}
        j = json.loads(_llm_content(r.json()))
        return {k: str(v).strip() for k, v in j.items() if k in values and isinstance(v, str) and v.strip()}
    except Exception as e:
        log.warning("openai transliterate failed: %s", e)
        return {}


def _meter(kind: str, qty: float, lang: str | None = None) -> None:
    from . import store
    store.usage(kind, qty, lang)


def _llm_content(resp_json: dict) -> str:
    _meter_llm(resp_json)
    return resp_json["choices"][0]["message"]["content"]


def _meter_llm(resp_json: dict) -> None:
    u = resp_json.get("usage") or {}
    if u:
        _meter("llm_in", u.get("prompt_tokens", 0))
        _meter("llm_out", u.get("completion_tokens", 0))


def _audio_seconds(audio: bytes, mime: str) -> float:
    """Length of the audio sent for transcription: exact for WAV (phone calls), estimated for browser audio."""
    if "wav" in mime:
        try:
            import io
            import wave
            with wave.open(io.BytesIO(audio)) as w:
                return w.getnframes() / float(w.getframerate())
        except Exception:
            pass
    return len(audio) / 4000.0  # browser opus/webm is roughly 32 kbps


def b64_ok(s: str | None) -> bool:
    try:
        return bool(s) and len(base64.b64decode(s, validate=True)) > 100
    except Exception:
        return False
