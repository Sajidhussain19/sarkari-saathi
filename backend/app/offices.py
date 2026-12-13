"""Offices (MeeSeva / CSC centres) and the estimated visit time.

After the form is filled, the citizen gets one office and one time to come, so a blind or
non-reading person makes a single trip instead of waiting in a queue or coming back. The
time is an estimate from that office's own queue on the officer's desk (applications
already booked, minutes per person, opening hours). It is not an official appointment.

The office list is demo data; a real deployment loads each district's centres.
"""
from __future__ import annotations

import datetime as dt
import os

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
MINUTES_PER_PERSON = int(os.getenv("MINUTES_PER_PERSON", "12"))
OPEN, LUNCH, LUNCH_END, CLOSE = dt.time(10, 0), dt.time(13, 30), dt.time(14, 0), dt.time(17, 0)
TRAVEL_MIN = 60  # from home: earliest suggested time is an hour from now

OFFICES = [
    {"id": "gnt-meeseva", "kind": "MeeSeva", "keys": ["guntur", "గుంటూరు", "गुंटूर"],
     "name": {"en": "MeeSeva Centre, Guntur", "hi": "मीसेवा केंद्र, गुंटूर", "te": "మీసేవ కేంద్రం, గుంటూరు"},
     "area": {"en": "Brodipet, Guntur", "hi": "ब्रोडीपेट, गुंटूर", "te": "బ్రాడీపేట, గుంటూరు"}},
    {"id": "vja-meeseva", "kind": "MeeSeva", "keys": ["vijayawada", "krishna", "విజయవాడ", "కృష్ణా", "विजयवाड़ा"],
     "name": {"en": "MeeSeva Centre, Vijayawada", "hi": "मीसेवा केंद्र, विजयवाड़ा", "te": "మీసేవ కేంద్రం, విజయవాడ"},
     "area": {"en": "Governorpet, Vijayawada", "hi": "गवर्नरपेट, विजयवाड़ा", "te": "గవర్నర్‌పేట, విజయవాడ"}},
    {"id": "hyd-meeseva", "kind": "MeeSeva", "keys": ["hyderabad", "secunderabad", "హైదరాబాద్", "హైదరాబాదు", "हैदराबाद"],
     "name": {"en": "MeeSeva Centre, Khairatabad", "hi": "मीसेवा केंद्र, खैरताबाद", "te": "మీసేవ కేంద్రం, ఖైరతాబాద్"},
     "area": {"en": "Khairatabad, Hyderabad", "hi": "खैरताबाद, हैदराबाद", "te": "ఖైరతాబాద్, హైదరాబాద్"}},
    {"id": "wgl-meeseva", "kind": "MeeSeva", "keys": ["warangal", "వరంగల్", "वारंगल"],
     "name": {"en": "MeeSeva Centre, Warangal", "hi": "मीसेवा केंद्र, वारंगल", "te": "మీసేవ కేంద్రం, వరంగల్"},
     "area": {"en": "Hanamkonda, Warangal", "hi": "हनमकोंडा, वारंगल", "te": "హనుమకొండ, వరంగల్"}},
    {"id": "gaya-csc", "kind": "CSC", "keys": ["gaya", "गया"],
     "name": {"en": "Common Service Centre, Gaya", "hi": "जन सेवा केंद्र, गया", "te": "కామన్ సర్వీస్ సెంటర్, గయ"},
     "area": {"en": "Station Road, Gaya", "hi": "स्टेशन रोड, गया", "te": "స్టేషన్ రోడ్, గయ"}},
    {"id": "lko-csc", "kind": "CSC", "keys": ["lucknow", "लखनऊ", "లక్నో"],
     "name": {"en": "Common Service Centre, Lucknow", "hi": "जन सेवा केंद्र, लखनऊ", "te": "కామన్ సర్వీస్ సెంటర్, లక్నో"},
     "area": {"en": "Hazratganj, Lucknow", "hi": "हज़रतगंज, लखनऊ", "te": "హజ్రత్‌గంజ్, లక్నో"}},
]
BY_ID = {o["id"]: o for o in OFFICES}
DEFAULT = os.getenv("DEFAULT_OFFICE", "gnt-meeseva")

WEEKDAYS = {
    "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
    "hi": ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"],
    "te": ["సోమవారం", "మంగళవారం", "బుధవారం", "గురువారం", "శుక్రవారం", "శనివారం", "ఆదివారం"],
}
MONTHS = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    "hi": ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"],
    "te": ["జనవరి", "ఫిబ్రవరి", "మార్చి", "ఏప్రిల్", "మే", "జూన్", "జూలై", "ఆగస్టు", "సెప్టెంబర్", "అక్టోబర్", "నవంబర్", "డిసెంబర్"],
}
TODAY = {"en": "today", "hi": "आज", "te": "ఈరోజు"}
TOMORROW = {"en": "tomorrow", "hi": "कल", "te": "రేపు"}


def match(district: str | None) -> str:
    """The office for the district the person said; the default office otherwise."""
    low = (district or "").lower()
    for o in OFFICES:
        if any(k in low for k in o["keys"]):
            return o["id"]
    return DEFAULT


def _open_at(t: dt.datetime) -> dt.datetime:
    """Move a time forward into opening hours (Mon-Sat 10:00-17:00, lunch 13:30-14:00)."""
    for _ in range(14):
        last_start = (dt.datetime.combine(t.date(), CLOSE, IST) - dt.timedelta(minutes=MINUTES_PER_PERSON)).time()
        if t.weekday() == 6 or t.time() > last_start:
            t = dt.datetime.combine(t.date() + dt.timedelta(days=1), OPEN, IST)
            continue
        if t.time() < OPEN:
            t = dt.datetime.combine(t.date(), OPEN, IST)
        if LUNCH <= t.time() < LUNCH_END:
            t = dt.datetime.combine(t.date(), LUNCH_END, IST)
        return t
    return t


def _round_up(t: dt.datetime, step: int) -> dt.datetime:
    t = t.replace(second=0, microsecond=0)
    extra = (-t.minute) % step
    return t + dt.timedelta(minutes=extra)


def estimate(office_id: str, booked: list[float], at_office: bool = False, now: dt.datetime | None = None) -> float:
    """Unix time to come to the counter. `booked` = visit times already given at this office.

    From home: at least an hour from now, then after everyone already booked, in 15-minute steps.
    At the office kiosk: as soon as the counter is free, in 5-minute steps."""
    now = (now or dt.datetime.now(IST)).astimezone(IST)
    step = 5 if at_office else 15
    t = _open_at(_round_up(now + dt.timedelta(minutes=0 if at_office else TRAVEL_MIN), step))
    for b in sorted(booked):
        bt = dt.datetime.fromtimestamp(b, IST)
        if bt + dt.timedelta(minutes=MINUTES_PER_PERSON) > t and bt < t + dt.timedelta(minutes=MINUTES_PER_PERSON):
            t = _open_at(_round_up(bt + dt.timedelta(minutes=MINUTES_PER_PERSON), step))
    return t.timestamp()


def when(ts: float, lang: str, now: dt.datetime | None = None) -> str:
    """'tomorrow, Monday 14 December, around 11:30 AM' in the person's language (easy to read aloud)."""
    now = (now or dt.datetime.now(IST)).astimezone(IST)
    t = dt.datetime.fromtimestamp(ts, IST)
    L = lang if lang in WEEKDAYS else "en"
    day = WEEKDAYS[L][t.weekday()]
    date = f"{t.day} {MONTHS[L][t.month - 1]}"
    rel = TODAY[L] if t.date() == now.date() else TOMORROW[L] if t.date() == now.date() + dt.timedelta(days=1) else ""
    h12, mm = (t.hour % 12) or 12, f"{t.minute:02d}"
    if L == "en":
        clock = f"{h12}:{mm} {'AM' if t.hour < 12 else 'PM'}"
        return f"{rel + ', ' if rel else ''}{day} {date}, around {clock}"
    part = {"hi": ("सुबह", "दोपहर", "शाम"), "te": ("ఉదయం", "మధ్యాహ్నం", "సాయంత్రం")}[L]
    p = part[0] if t.hour < 12 else part[1] if t.hour < 16 else part[2]
    about = {"hi": "लगभग", "te": "సుమారు"}[L]
    return f"{rel + ', ' if rel else ''}{day} {date}, {p} {about} {h12}:{mm}"


def public(o: dict, lang: str = "en") -> dict:
    return {"id": o["id"], "kind": o["kind"], "name": o["name"].get(lang) or o["name"]["en"], "name_en": o["name"]["en"],
            "area": o["area"].get(lang) or o["area"]["en"]}


# ------------------------------------------------------------------ ration shops (fair price shops)
# Typical hours: 8 AM-12 noon and 4-8 PM, every day during distribution. A few minutes per family
# (fingerprint on the e-PoS machine, weighing). From home the earliest suggested time is 30 minutes away.
RATION_SESSIONS = [(dt.time(8, 0), dt.time(12, 0)), (dt.time(16, 0), dt.time(20, 0))]
RATION_MINUTES = int(os.getenv("RATION_MINUTES_PER_FAMILY", "5"))
RATION_LEAD = 30


def shop_office(shop: str, lang: str = "en") -> dict:
    names = {"en": f"Ration shop No. {shop}", "hi": f"राशन दुकान नं. {shop}", "te": f"రేషన్ షాపు నం. {shop}"}
    return {"id": f"shop:{shop}", "kind": "Ration shop", "name": names.get(lang, names["en"]), "name_en": names["en"], "area": ""}


def _ration_open_at(t: dt.datetime) -> dt.datetime:
    for _ in range(10):
        for start, end in RATION_SESSIONS:
            last = (dt.datetime.combine(t.date(), end, IST) - dt.timedelta(minutes=RATION_MINUTES)).time()
            if t.time() < start:
                return dt.datetime.combine(t.date(), start, IST)
            if start <= t.time() <= last:
                return t
        t = dt.datetime.combine(t.date() + dt.timedelta(days=1), dt.time(0, 0), IST)
    return t


def estimate_ration(booked: list[float], at_office: bool = False, now: dt.datetime | None = None) -> float:
    """Time to come to the ration shop: after everyone already booked there, in 5-minute steps."""
    now = (now or dt.datetime.now(IST)).astimezone(IST)
    t = _ration_open_at(_round_up(now + dt.timedelta(minutes=0 if at_office else RATION_LEAD), 5))
    for b in sorted(booked):
        bt = dt.datetime.fromtimestamp(b, IST)
        if bt + dt.timedelta(minutes=RATION_MINUTES) > t and bt < t + dt.timedelta(minutes=RATION_MINUTES):
            t = _ration_open_at(_round_up(bt + dt.timedelta(minutes=RATION_MINUTES), 5))
    return t.timestamp()


def queue_number(visit_at: float, booked: list[float]) -> int:
    """Place in that day's queue at the shop: everyone booked earlier the same day, plus one."""
    day = dt.datetime.fromtimestamp(visit_at, IST).date()
    return 1 + sum(1 for b in booked if b < visit_at and dt.datetime.fromtimestamp(b, IST).date() == day)
