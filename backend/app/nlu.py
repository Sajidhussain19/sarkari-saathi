"""Understanding one spoken answer. Shared by the web app and the phone-call channel.

Rules first; the LLM is a fallback for intent and for long or chatty name/place answers.
Numbers, dates and codes always come from the validated rule parse when it succeeds,
because a confident-but-wrong digit (62 heard as 72) is worse than asking again.
"""
from __future__ import annotations

import logging
import re

from . import extract, providers
from .schemes import FIELD_BY_ID, SCHEMES

log = logging.getLogger("saathi.nlu")

EXACT_TYPES = ("age", "date", "phone", "aadhaar", "account", "ifsc", "shop", "card", "id")


async def understand(step: str, text: str, field_id: str | None = None, allow_llm: bool = True) -> dict:
    text = extract.normalize(text)
    out: dict = {"text": text, "command": extract.detect_command(text)}
    if step == "yesno":
        out["answer"] = extract.parse_yes_no(text)
        out["correction"] = extract.is_correction(text)  # "no, it is sixty two"
        return out
    if step == "intent":
        res = extract.detect_intent(text)
        res["source"] = "rules"
        if res["confidence"] < 0.7 and allow_llm and providers.status()["openai"]:
            llm = await providers.openai_intent(text, list(SCHEMES))
            if llm and llm["scheme"] and llm["confidence"] >= res["confidence"]:
                res = {**llm, "source": "llm"}
        out.update(res)
        return out
    if step != "field":
        raise ValueError("unknown step")

    f = FIELD_BY_ID.get(field_id or "")
    if not f:
        raise ValueError("unknown field")
    rule = extract.extract_field(f["type"], text)
    result = {**rule, "value_en": None, "source": "rules"}
    exact = f["type"] in EXACT_TYPES
    # Short, clean names and places are handled by the rules too, which saves a model round trip.
    short_clean = (f["type"] in ("name", "text") and rule["error"] is None
                   and len(str(rule["value"]).split()) <= 3 and len(text.split()) <= 7)
    if (exact or short_clean) and rule["error"] is None:
        if short_clean and re.fullmatch(r"[A-Za-z .]+", str(rule["value"])):
            result["value_en"] = rule["value"]
        out["field"] = result
        return out
    if allow_llm and providers.status()["openai"]:
        llm = await providers.openai_extract(f["type"], f["label"]["en"], text)
        if llm and llm["value"]:
            v = llm["value"]
            if f["type"] in ("phone", "aadhaar", "account"):
                v = re.sub(r"\D", "", v)
            if f["type"] == "ifsc":
                v = v.upper().replace(" ", "")
            err = extract.validate(f["type"], v)
            # Never let the AI add or change digits of a number: if our parser heard digits, they decide.
            rule_digits = re.sub(r"\D", "", str(rule.get("value") or ""))
            if f["type"] in ("phone", "aadhaar", "account", "shop", "card", "id") and rule_digits and v != rule_digits:
                out["field"] = result
                log.info("field %s: AI digits ignored, keeping what was heard", f["id"])
                return out
            # Trust the LLM only when its answer passes the same validator; otherwise keep the rule result.
            if err is None or result["error"] is not None:
                result = {"value": v, "value_en": llm.get("value_en"), "error": err, "source": "llm"}
    out["field"] = result
    log.info("field %s source=%s error=%s", f["id"], result["source"], result["error"])
    return out


async def add_english_spellings(data: dict, field_types: dict[str, str]) -> dict:
    """Fill value_en for names and places spoken in Hindi or Telugu script, so the operator can copy
    them straight into an English portal. One model call per application; no-op without a key."""
    todo = {k: str(v.get("value") or "") for k, v in data.items()
            if field_types.get(k) in ("name", "text") and v.get("value") and not v.get("value_en")
            and not re.fullmatch(r"[A-Za-z .]+", str(v.get("value")))}
    if not todo:
        return data
    eng = await providers.openai_transliterate(todo)
    for k, v in eng.items():
        if re.fullmatch(r"[A-Za-z .'-]+", v):
            data[k] = {**data[k], "value_en": v}
    return data
