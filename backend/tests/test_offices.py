"""Office choice and the estimated visit time."""
import datetime as dt

from fastapi.testclient import TestClient

from app import offices, store
from app.main import app

IST = offices.IST
client = TestClient(app)


def at(y, m, d, h, mi=0):
    return dt.datetime(y, m, d, h, mi, tzinfo=IST)


def hm(ts):
    t = dt.datetime.fromtimestamp(ts, IST)
    return t.strftime("%a %H:%M")


def test_match_district_to_office():
    assert offices.match("Guntur") == "gnt-meeseva"
    assert offices.match("గుంటూరు జిల్లా") == "gnt-meeseva"
    assert offices.match("गया") == "gaya-csc"
    assert offices.match("somewhere else") == offices.DEFAULT


def test_from_home_is_an_hour_ahead_in_opening_hours():
    assert hm(offices.estimate("x", [], now=at(2026, 12, 14, 9, 0))) == "Mon 10:00"     # before opening
    assert hm(offices.estimate("x", [], now=at(2026, 12, 14, 10, 7))) == "Mon 11:15"    # +1h, 15-min steps
    assert hm(offices.estimate("x", [], now=at(2026, 12, 14, 12, 40))) == "Mon 14:00"   # lunch skipped
    assert hm(offices.estimate("x", [], now=at(2026, 12, 14, 16, 30))) == "Tue 10:00"   # after closing
    assert hm(offices.estimate("x", [], now=at(2026, 12, 13, 11, 0))) == "Mon 10:00"    # Sunday closed


def test_people_already_booked_push_the_time():
    now = at(2026, 12, 14, 9, 0)
    first = offices.estimate("x", [], now=now)
    second = offices.estimate("x", [first], now=now)
    third = offices.estimate("x", [first, second], now=now)
    assert [hm(first), hm(second), hm(third)] == ["Mon 10:00", "Mon 10:15", "Mon 10:30"]


def test_kiosk_at_office_is_soon():
    assert hm(offices.estimate("x", [], at_office=True, now=at(2026, 12, 14, 11, 2))) == "Mon 11:05"


def test_when_reads_naturally():
    now = at(2026, 12, 13, 12, 0)
    ts = at(2026, 12, 14, 11, 30).timestamp()
    assert offices.when(ts, "en", now) == "tomorrow, Monday 14 December, around 11:30 AM"
    assert offices.when(ts, "te", now) == "రేపు, సోమవారం 14 డిసెంబర్, ఉదయం సుమారు 11:30"
    assert offices.when(at(2026, 12, 16, 14, 15).timestamp(), "hi", now) == "बुधवार 16 दिसंबर, दोपहर लगभग 2:15"


def test_application_gets_office_and_visit_and_desk_sorted():
    a = store.create("en", "old_age_pension", {"district": {"value": "Warangal"}}, [], channel="phone")
    b = store.create("en", "old_age_pension", {"district": {"value": "Warangal"}}, [], channel="phone")
    va, vb = store.get(a), store.get(b)
    assert va["office_id"] == "wgl-meeseva" and vb["visit_at"] > va["visit_at"]
    info = client.get(f"/api/applications/{a}?lang=te").json()["visit"]
    assert info["office"]["name"] == "మీసేవ కేంద్రం, వరంగల్" and info["when"]
    q = client.get("/api/operator/queue").json()["waiting"]
    times = [x["visit_at"] for x in q]
    assert times == sorted(times)


def test_offices_endpoint_puts_nearest_first():
    r = client.get("/api/offices?lang=hi&district=गया").json()["offices"]
    assert r[0]["id"] == "gaya-csc" and r[0]["nearest"] and r[0]["when"]
    assert len(r) == len(offices.OFFICES)


def test_chosen_office_is_kept():
    a = store.create("en", "old_age_pension", {"district": {"value": "Guntur"}}, [], office_id="lko-csc")
    assert store.get(a)["office_id"] == "lko-csc"


def test_ration_shop_hours_and_queue():
    # Sunday 11:50 from home: +30 min lands in the lunch gap, so the evening session at 4 PM.
    assert hm(offices.estimate_ration([], now=at(2026, 12, 13, 11, 50))) == "Sun 16:00"
    first = offices.estimate_ration([], now=at(2026, 12, 13, 7, 0))
    second = offices.estimate_ration([first], now=at(2026, 12, 13, 7, 0))
    assert [hm(first), hm(second)] == ["Sun 08:00", "Sun 08:05"]
    assert offices.queue_number(second, [first]) == 2
    assert hm(offices.estimate_ration([], now=at(2026, 12, 13, 19, 58))) == "Mon 08:00"


def test_officer_window_gives_12_slots_then_full():
    from app import call
    now = dt.datetime.now(IST)
    start = (now + dt.timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
    if start.hour >= 23:
        return  # the test needs a window inside today
    shop = "8642"
    s, e = f"{start.hour}:00", f"{start.hour + 1}:00"
    r = client.post("/api/operator/availability", json={"shop": shop, "start": s, "end": e}).json()
    assert r["set"] and r["slots"] == 12 and r["left"] == 12
    got = []
    for i in range(13):
        a = store.create("en", "ration_card", {"ration_shop": {"value": shop}}, [], channel="phone")
        got.append(store.visit_info(store.get(a), "en"))
    times = [g["at"] for g in got[:12]]
    assert [g["queue_no"] for g in got[:12]] == list(range(1, 13))
    assert all(round(b - a) == 300 for a, b in zip(times, times[1:]))  # 5 minutes apart
    assert times[0] == start.timestamp()
    assert got[12]["full"] and got[12]["queue_no"] is None and got[12]["window"]
    assert client.get(f"/api/operator/availability?shop={shop}").json()["left"] == 0
    assert "full" in call.t("rationFull", "en", shop="Ration shop No. 8642", window=got[12]["window"], id="SS 1")
