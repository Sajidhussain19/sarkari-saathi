"""Whole phone calls through the engine, in Hindi, Telugu and English, plus the operator handoff."""
import asyncio

from fastapi.testclient import TestClient

from app import call, extract, store
from app.main import app

AADHAAR = "234123412346"  # passes the Verhoeff check


def raw(sid, text="", digits=""):
    return asyncio.run(call.turn(sid, text, digits, allow_llm=False))


def run(sid, text="", digits=""):
    """One caller turn. The older pension tests are about other things, so when Saathi asks
    'is this a new registration?' they answer yes (new) automatically; the tests below check that step."""
    r = raw(sid, text, digits)
    if r.get("phase") == "isNew":
        r = raw(sid, digits="1")
    return r


def test_aadhaar_fixture_is_valid():
    assert extract.verhoeff_ok(AADHAAR)


def test_full_widow_call_hindi_by_voice():
    r = call.start("sim")
    sid = r["session"]
    assert r["expect"] == "lang"
    r = run(sid, "हिंदी")
    assert r["lang"] == "hi" and r["phase"] == "intent"
    r = run(sid, "मेरे पति नहीं रहे, मुझे पेंशन चाहिए")
    assert r["phase"] == "confirmScheme"
    r = run(sid, "हाँ")
    assert r["phase"] == "elig"
    for _ in range(3):
        r = run(sid, "हाँ जी")
    assert r["phase"] == "consent" and "सहमत" in r["say"]
    r = run(sid, "हाँ")
    assert r["phase"] == "field" and r["field"]["id"] == "full_name"
    answers = [
        "मेरा नाम कमला देवी है", "रमेश कुमार", "पंद्रह मार्च दो हज़ार चौबीस", "पचपन साल", "रामपुर", "गया",
        "नौ आठ सात छह पाँच चार तीन दो एक शून्य", "दो तीन चार एक दो तीन चार एक दो तीन चार छह",
        "एक दो तीन चार पाँच छह सात आठ नौ", "एस बी आई एन ज़ीरो ज़ीरो ज़ीरो एक दो तीन चार",
    ]
    for a in answers:
        r = run(sid, a)
        assert r["field"]["sub"] == "confirm", (a, r["say"])
        r = run(sid, "हाँ")
    assert r["end"] and r["app_id"]
    assert "मी-सेवा" in r["say"] and "एस एस" not in r["say"]
    saved = store.get(r["app_id"])
    assert saved["channel"] == "phone" and saved["status"] == "prepared"
    assert saved["data"]["aadhaar"]["value"] == "XXXXXXXX2346"  # full Aadhaar never stored
    assert saved["data"]["full_name"]["value"] == "कमला देवी"
    assert saved["consent_at"]


def test_keypad_only_call_telugu_old_age():
    sid = call.start("sim")["session"]
    run(sid, digits="2")  # Telugu
    r = run(sid, "నాకు వృద్ధాప్య పింఛను కావాలి")
    assert r["phase"] == "confirmScheme"
    r = run(sid, digits="1")
    for _ in range(3):
        r = run(sid, digits="1")
    r = run(sid, digits="1")  # consent
    assert r["field"]["id"] == "full_name"
    for a in ["లక్ష్మి దేవి", "వెంకటేశ్వర్లు"]:
        run(sid, a)
        run(sid, digits="1")
    r = run(sid, digits="68#")  # age typed on the keypad
    assert r["field"]["sub"] == "confirm" and "6 8" not in r["say"]
    run(sid, digits="1")
    for a in ["కొండాపూర్", "నల్గొండ"]:
        run(sid, a)
        run(sid, digits="1")
    for keys in ["9876543210#", AADHAAR + "#", "123456789#"]:
        r = run(sid, digits=keys)
        assert r["field"]["sub"] == "confirm", r["say"]
        r = run(sid, digits="1")
    r = run(sid, "SBIN0001234")
    r = run(sid, digits="1")
    assert r["end"] and store.get(r["app_id"])["scheme"] == "old_age_pension"


def test_help_correction_back_and_repeat_english():
    sid = call.start("sim")["session"]
    run(sid, "English")
    run(sid, "my husband passed away I need pension")
    run(sid, "yes")
    for _ in range(3):
        run(sid, "yes")
    run(sid, "yes")
    # jump to the age field
    for a in ["Kamla Devi", "Ramesh Kumar", "15 March 2024"]:
        run(sid, a)
        run(sid, "yes")
    r = run(sid, "fifty two")
    assert "5 2" not in r["say"] and r["field"]["sub"] == "confirm"
    r = run(sid, "no, it is sixty two")  # correction carries the new answer
    assert r["field"]["sub"] == "confirm" and "62" in r["say"]
    run(sid, "yes")
    run(sid, "Rampur")
    run(sid, "yes")
    run(sid, "Gaya")
    run(sid, "yes")
    run(sid, "9876543210")
    run(sid, "yes")
    run(sid, AADHAAR)
    run(sid, "yes")
    run(sid, "123456789")
    run(sid, "yes")
    r = run(sid, "what is IFSC?")
    assert "branch" in r["say"] and r["field"]["id"] == "ifsc"
    r = run(sid, digits="0")
    assert r["say"] == call.get(sid)["last"]
    r = run(sid, digits="*")  # back to the bank account
    assert r["field"]["id"] == "bank_account"


def test_bad_aadhaar_checksum_is_caught_on_the_call():
    sid = call.start("sim")["session"]
    run(sid, digits="3")
    run(sid, "old age pension")
    for _ in range(5):
        run(sid, digits="1")
    for a in ["Ram Lal", "Shyam Lal", "70", "Rampur", "Gaya", "9876543210"]:
        run(sid, a)
        run(sid, digits="1")
    r = run(sid, digits="234123412345#")  # one digit wrong
    assert "valid" in r["say"] and r["field"]["sub"] == "ask"


def test_declining_consent_ends_without_saving():
    before = len(store.list_all())
    sid = call.start("sim")["session"]
    run(sid, digits="3")
    run(sid, "widow pension")
    for _ in range(4):
        run(sid, digits="1")
    r = run(sid, digits="2")  # no consent
    assert r["end"] and not r["app_id"]
    assert len(store.list_all()) == before


def test_silence_three_times_ends_call():
    sid = call.start("sim")["session"]
    run(sid, digits="1")
    run(sid)
    run(sid)
    r = run(sid)
    assert r["end"]


def test_not_eligible_widow_is_offered_old_age():
    sid = call.start("sim")["session"]
    run(sid, digits="3")
    run(sid, "widow pension")
    run(sid, "yes")
    run(sid, "yes")
    r = run(sid, "no")  # husband alive
    assert r["phase"] == "offerOldAge"


def test_help_detection_does_not_eat_answers():
    assert extract.detect_command("IFSC kya hai") == "help"
    assert extract.detect_command("ఐఎఫ్ఎస్సీ అంటే ఏమిటి") == "help"
    assert extract.detect_command("आधार क्या होता है") == "help"
    assert extract.detect_command("mera naam Kamla Devi hai") is None
    assert extract.detect_command("SBIN0001234") is None
    assert extract.is_correction("nahi, baasath") is True
    assert extract.is_correction("nahi galat hai") is False
    assert extract.is_correction("no") is False


# ------------------------------------------------------------ HTTP: web consent, operator, twilio
client = TestClient(app)


def _web_payload(consent=True):
    data = {
        "full_name": "Kamla Devi", "husband_name": "Ramesh Kumar", "death_date": "2024-03-15", "age": "55",
        "village": "Rampur", "district": "Gaya", "mobile": "9876543210", "aadhaar": AADHAAR,
        "bank_account": "123456789", "ifsc": "SBIN0001234",
    }
    return {"lang": "en", "scheme": "widow_pension", "consent": consent,
            "data": {k: {"value": v, "value_en": v} for k, v in data.items()}}


def test_web_submit_needs_consent():
    r = client.post("/api/applications", json=_web_payload(consent=False))
    assert r.status_code == 422 and "consent" in r.json()["errors"]


def test_operator_flow_end_to_end():
    app_id = client.post("/api/applications", json=_web_payload()).json()["id"]
    assert client.get(f"/api/applications/{app_id}").json()["status"] == "prepared"
    op = client.get(f"/api/operator/applications/{app_id}").json()
    aad = next(f for f in op["fields"] if f["id"] == "aadhaar")
    assert aad["value"] == "XXXXXXXX2346" and op["consent"]
    assert client.post(f"/api/operator/applications/{app_id}/submit", json={"portal_ref": "AASARA/2026/77812"}).json()["ok"]
    assert client.get(f"/api/applications/{app_id}").json()["status"] == "submitted"
    assert client.get(f"/api/operator/applications/{app_id}").json()["portal_ref"] == "AASARA/2026/77812"


def test_operator_token_enforced(monkeypatch):
    monkeypatch.setenv("OPERATOR_TOKEN", "s3cret")
    app_id = client.post("/api/applications", json=_web_payload()).json()["id"]
    assert client.get(f"/api/operator/applications/{app_id}").status_code == 401
    assert client.get(f"/api/operator/applications/{app_id}?token=s3cret").status_code == 200


def test_pdf_html_has_operator_qr():
    from app.pdf import render_html
    app_id = client.post("/api/applications", json=_web_payload()).json()["id"]
    html = render_html(store.get(app_id), "https://example.org")
    assert "data:image/png;base64," in html and "XXXX XXXX 2346" in html and "MeeSeva" in html


def test_twilio_webhook_returns_twiml():
    r = client.post("/api/call/twilio/voice", data={"CallSid": "CA123", "From": "+919876543210"})
    assert r.status_code == 200 and "<Gather" in r.text and "<Record" in r.text and "<Say" in r.text
    r = client.post("/api/call/twilio/turn?s=TCA123&m=keys", data={"Digits": "2"})
    assert "te-IN" in r.text
    r = client.post("/api/call/twilio/turn?s=TCA123&m=silence", data={})
    assert "<Response>" in r.text


def test_simulator_api():
    r = client.post("/api/call/start", json={}).json()
    r = client.post("/api/call/turn", json={"session": r["session"], "digits": "3"}).json()
    assert r["lang"] == "en" and r["phase"] == "intent"


# ------------------------------------------------------------ kiosk + disability pension + desk inbox
def test_kiosk_disability_pension_hindi_to_officer_desk():
    r = call.start("kiosk")
    sid = r["session"]
    r = run(sid, digits="1")
    assert "स्क्रीन" in r["say"]  # kiosk wording, not phone keys
    r = run(sid, "मुझे दिखाई नहीं देता, पेंशन चाहिए")
    assert r["phase"] == "confirmScheme" and r["scheme"] == "दिव्यांग पेंशन"
    assert "स्क्रीन पर दबाइए" in r["say"]
    run(sid, digits="1")
    r = run(sid, "हाँ")
    assert r["phase"] == "elig"
    run(sid, "हाँ")
    r = run(sid, "हाँ")
    assert r["phase"] == "consent"
    r = run(sid, digits="1")
    assert r["field"]["id"] == "full_name"
    for a in ["सुरेश कुमार", "रामलाल", "दिखाई नहीं देता", "पैंतालीस", "रामपुर", "गया"]:
        r = run(sid, a)
        assert r["field"]["sub"] == "confirm", (a, r["say"])
        r = run(sid, digits="1")
    for keys in ["9876543210#", AADHAAR + "#", "123456789#"]:
        run(sid, digits=keys)
        r = run(sid, digits="1")
    run(sid, "SBIN0001234")
    shown = {x["label"]: x["value"] for x in call.get(sid) and r["filled"]}
    assert "XXXX XXXX 2346" in shown.values()  # the screen never shows the full Aadhaar
    r = run(sid, digits="1")
    assert r["end"] and r["app_id"] and "अधिकारी की डेस्क" in r["say"]
    assert any("सदरम" in d for d in r["docs"])
    saved = store.get(r["app_id"])
    assert saved["channel"] == "kiosk" and saved["scheme"] == "disability_pension"
    assert saved["data"]["disability_type"]["value"] == "दिखाई नहीं देता"
    q = client.get("/api/operator/queue").json()["waiting"]
    assert any(a["id"] == r["app_id"] and a["channel"] == "kiosk" for a in q)


def test_disability_needs_certificate():
    sid = call.start("kiosk")["session"]
    run(sid, digits="3")
    run(sid, "I am blind, I need a pension")
    run(sid, "yes")
    r = run(sid, "no")  # no disability certificate
    assert r["end"] and "SADAREM" in r["say"]


def test_desk_inbox_hides_filed_applications():
    app_id = client.post("/api/applications", json=_web_payload()).json()["id"]
    assert any(a["id"] == app_id for a in client.get("/api/operator/queue").json()["waiting"])
    client.post(f"/api/operator/applications/{app_id}/submit", json={"portal_ref": "ACK-1"})
    assert not any(a["id"] == app_id for a in client.get("/api/operator/queue").json()["waiting"])


def test_web_disability_application():
    p = _web_payload()
    p["scheme"] = "disability_pension"
    p["data"].pop("husband_name"); p["data"].pop("death_date")
    p["data"]["guardian_name"] = {"value": "Ram Lal", "value_en": "Ram Lal"}
    p["data"]["disability_type"] = {"value": "cannot see", "value_en": "cannot see"}
    r = client.post("/api/applications", json=p)
    assert r.status_code == 200, r.text


# ------------------------------------------------------------ finale-day fixes
def _to_name_field(lang_key="3", intent="I need old age pension"):
    sid = call.start("kiosk")["session"]
    run(sid, digits=lang_key)
    run(sid, intent)
    for _ in range(5):
        run(sid, digits="1")
    return sid


def test_dont_know_and_skip_get_help_not_saved_as_name():
    sid = _to_name_field()
    for said in ["I don't know", "skip", "pata nahi"]:
        r = run(sid, said)
        assert r["field"]["id"] == "full_name" and r["field"]["sub"] == "ask", said
        assert "Aadhaar card" in r["say"]  # the plain explanation for this question
    sid = _to_name_field("2", "నాకు వృద్ధాప్య పింఛను కావాలి")
    r = run(sid, "నాకు తెలియదు")
    assert r["field"]["sub"] == "ask" and "ఆధార్" in r["say"]


def test_repeat_after_error_repeats_the_question():
    sid = _to_name_field()
    r = run(sid, "12345")  # error: names have no digits
    assert "numbers" in r["say"]
    r = run(sid, "repeat")
    assert "full name" in r["say"]
    r = run(sid, digits="0")
    assert "full name" in r["say"]


def test_aadhaar_starting_with_one_gets_the_right_message():
    assert extract.validate("aadhaar", "123456789012") == "bad_aadhaar_start"


def test_trace_shows_decisions_but_never_a_full_aadhaar():
    sid = _to_name_field()
    for a in ["Ram Lal", "Shyam Lal", "70", "Rampur", "Gaya", "9876543210"]:
        r = run(sid, a)
        assert r["trace"]["source"] == "rules" and all(c["ok"] for c in r["trace"]["checks"])
        run(sid, digits="1")
    r = run(sid, AADHAAR)
    tr = r["trace"]
    assert AADHAAR not in str(tr) and tr["value"] == "XXXX XXXX 2346"
    assert any(c["check"] == "Verhoeff check digit" and c["ok"] for c in tr["checks"])
    r = run(sid, digits="2")  # "no" -> asked for the Aadhaar again
    assert r["field"]["id"] == "aadhaar"
    r = run(sid, digits="234123412345#")  # one digit wrong, typed on the keypad
    assert AADHAAR[:8] not in str(r["trace"]) and any(not c["ok"] for c in r["trace"]["checks"])


def test_samples_seeded_only_into_an_empty_desk(tmp_path, monkeypatch):
    import importlib
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    import app.store as st
    importlib.reload(st)
    try:
        assert st.seed_samples_if_empty() == 3 and st.seed_samples_if_empty() == 0
        assert {a["channel"] for a in st.list_all()} == {"phone", "kiosk"}
        ration = [a for a in st.list_all() if a["scheme"] == "ration_card"]
        assert sorted(a["queue_no"] for a in ration) == [1, 2] and {a["office_id"] for a in ration} == {"shop:2104"}
        pension = [a for a in st.list_all() if a["scheme"] == "old_age_pension"][0]
        assert pension["data"]["aadhaar"]["value"] == "XXXXXXXX2346" and pension["office_id"] == "gnt-meeseva"
    finally:
        monkeypatch.undo()
        importlib.reload(st)


def test_outbound_call_only_to_allowlisted_numbers(monkeypatch):
    from app import telephony
    monkeypatch.setenv("TWILIO_ACCOUNT_SID", "AC123")
    monkeypatch.setenv("TWILIO_AUTH_TOKEN", "tok")
    monkeypatch.setenv("TWILIO_FROM", "+15550001111")
    monkeypatch.setenv("CALL_ALLOWLIST", "9000000001, +919000000002")
    calls = []

    class R:
        status_code = 201
        text = ""
    monkeypatch.setattr(telephony.httpx, "post", lambda url, **kw: calls.append((url, kw["data"])) or R())
    assert client.post("/api/call/twilio/outbound", json={"to": "9123456789"}).status_code == 400
    assert not calls
    r = client.post("/api/call/twilio/outbound", json={"to": "90000 00001"})
    assert r.status_code == 200 and calls[0][1]["To"] == "+919000000001"
    assert calls[0][1]["Url"].endswith("/api/call/twilio/voice")
    assert client.get("/api/health").json()["phone"]["outbound"] is True


def _filed_app(lang="te"):
    return store.create(lang, "old_age_pension", {"full_name": {"value": "లక్ష్మమ్మ", "value_en": "Lakshmamma"}}, [], channel="phone")


def test_status_check_by_keypad_reads_status_in_telugu():
    app_id = _filed_app()
    sid = call.start("sim")["session"]
    run(sid, digits="2")
    r = run(sid, digits="9")
    assert r["phase"] == "status" and r["expect"] == "number"
    r = run(sid, digits=app_id[3:].replace("-", "") + "#")
    assert r["end"] and "లక్ష్మమ్మ" in r["say"] and "సిద్ధంగా" in r["say"]
    assert call.get(sid)["checked"] == {"id": app_id, "status": "prepared"}


def test_status_check_by_voice_after_filing_english():
    app_id = _filed_app("en")
    store.set_status(app_id, "approved", None)
    sid = call.start("sim")["session"]
    run(sid, "English")
    r = run(sid, "where is my application status")
    assert r["phase"] == "status"
    spoken_digits = " ".join(app_id[3:].replace("-", ""))
    r = run(sid, spoken_digits)
    assert r["end"] and "approved" in r["say"] and "Lakshmamma" in r["say"]


def test_status_check_unknown_token_retries_then_gives_up():
    sid = call.start("sim")["session"]
    run(sid, digits="3")
    run(sid, digits="9")
    r = run(sid, digits="11112222#")
    assert not r["end"] and "could not find" in r["say"]
    r = run(sid, digits="123#")
    assert not r["end"]
    r = run(sid, digits="11112222#")
    assert r["end"] and "counter" in r["say"]


def test_live_view_shows_progress_with_aadhaar_masked():
    sid = call.start("kiosk")["session"]
    run(sid, digits="3")
    run(sid, "I need old age pension")
    for _ in range(5):  # confirm scheme, 3 eligibility questions, consent
        run(sid, digits="1")
    run(sid, "Lakshmamma"); run(sid, digits="1")
    live = {x["id"]: x for x in call.live()}[sid[-6:]]
    assert live["channel"] == "kiosk" and live["phase"] == "field"
    assert live["filled"][0]["value"] == "Lakshmamma" and live["current"]["index"] == 1
    # Walk to the Aadhaar field and check it never appears in full in the live feed.
    s = call.get(sid)
    aid = [i for i, f in enumerate(call._fields(s)) if f["type"] == "aadhaar"][0]
    s["field"], s["sub"] = aid, "ask"
    run(sid, digits=AADHAAR + "#")
    blob = str(client.get("/api/call/live").json())
    assert AADHAAR not in blob and "XXXX XXXX 2346" in blob
    run(sid, digits="1")
    assert AADHAAR not in str(client.get("/api/call/live").json())


def test_live_view_needs_operator_token(monkeypatch):
    monkeypatch.setenv("OPERATOR_TOKEN", "s3cret")
    assert client.get("/api/call/live").status_code == 401
    assert client.get("/api/call/live?token=s3cret").status_code == 200


def test_call_ends_with_office_and_visit_time():
    sid = call.start("sim")["session"]
    run(sid, digits="3")
    run(sid, "I need old age pension")
    for _ in range(5):
        run(sid, digits="1")
    answers = {"name": "Lakshmamma", "text": "Guntur", "age": "68#", "phone": "9876543210#", "aadhaar": AADHAAR + "#",
               "account": "123456789#", "ifsc": "SBIN0001234"}
    r = None
    for _ in range(30):
        s = call.get(sid)
        if s["phase"] == "done":
            break
        f = call._fields(s)[s["field"]]
        if s["sub"] == "confirm":
            r = run(sid, digits="1"); continue
        a = answers.get(f["type"], "Guntur")
        r = run(sid, digits=a) if a.endswith("#") else run(sid, a)
    assert r["end"] and r["visit"]["office"]["name_en"] == "MeeSeva Centre, Guntur"
    assert "Please come" in r["say"] and r["visit"]["when"] in r["say"]
    assert {x["id"]: x for x in call.live()}[sid[-6:]]["visit"]["office"]["id"] == "gnt-meeseva"


def test_ration_pickup_call_gives_queue_number_and_time_telugu():
    sid = call.start("sim")["session"]
    run(sid, digits="2")
    r = run(sid, "నాకు రేషన్ తీసుకోవాలి")
    assert r["phase"] == "confirmScheme"
    r = run(sid, digits="1")
    assert r["phase"] == "consent" and "షాపు నంబర్" in r["say"]  # no eligibility questions
    r = run(sid, digits="1")
    assert r["field"]["id"] == "ration_shop" and r["expect"] == "number"
    for said in ["రెండు ఒకటి సున్నా నాలుగు", "rendu enimidi okati rendu mudu nalugu aidu aaru yedu enimidi tommidi sunna",
                 "రామయ్య", "లక్ష్మమ్మ"]:
        r = run(sid, said)
        assert r["field"]["sub"] == "confirm", (said, r["say"])
        r = run(sid, digits="1")
    assert r["end"] and r["visit"]["queue_no"] >= 1
    assert "క్యూలో మీ నంబర్" in r["say"] and "రేషన్ షాపు నం. 2104" in r["say"]
    saved = store.get(r["app_id"])
    assert saved["data"]["ration_card_no"]["value"] == "281234567890" and saved["office_id"] == "shop:2104"
    # the next family at the same shop gets the next place
    b = store.create("te", "ration_card", {"ration_shop": {"value": "2104"}}, [], channel="phone")
    assert store.get(b)["queue_no"] == r["visit"]["queue_no"] + 1


def test_ration_status_check_reads_queue_number():
    a = store.create("en", "ration_card", {"ration_shop": {"value": "7788"}, "head_name": {"value": "Ramaiah"}}, [], channel="phone")
    sid = call.start("sim")["session"]
    run(sid, digits="3"); run(sid, digits="9")
    r = run(sid, digits=a[3:].replace("-", "") + "#")
    assert r["end"] and "queue is 1" in r["say"] and "Ration shop No. 7788" in r["say"]


def test_menu_first_then_ration_questions():
    sid = call.start("sim")["session"]
    r = run(sid, digits="2")  # Telugu
    assert r["phase"] == "intent" and "ఏ దరఖాస్తు కోసం వచ్చారు" in r["say"]
    assert [m["id"] for m in r["menu"]][:2] == ["ration_card", "old_age_pension"]
    r = run(sid, digits="1")  # 1 = ration application
    assert r["phase"] == "consent" and r["say"].startswith("రేషన్ దరఖాస్తు.")
    r = run(sid, digits="1")
    assert r["field"]["id"] == "ration_shop"


def test_menu_by_saying_the_number_and_pension_gets_eligibility():
    sid = call.start("sim")["session"]
    run(sid, digits="3")
    r = raw(sid, "two")
    assert r["phase"] == "isNew" and r["say"].startswith("Old-age Pension. Is this a new registration?")
    r = raw(sid, digits="1")
    assert r["phase"] == "elig" and r["say"].startswith("First, three quick questions.")
    sid = call.start("kiosk")["session"]
    run(sid, digits="1")
    r = run(sid, "राशन आवेदन")
    assert r["phase"] == "confirmScheme" and "राशन आवेदन" in r["say"]


def test_existing_pensioner_skips_eligibility_new_one_gets_it():
    sid = call.start("sim")["session"]
    raw(sid, digits="3")
    r = raw(sid, digits="2")  # old-age pension
    assert r["phase"] == "isNew"
    r = raw(sid, digits="2")  # no: already registered
    assert r["phase"] == "consent" and "already registered" in r["say"]
    r = raw(sid, digits="1")
    assert r["phase"] == "field" and r["field"]["id"] == "full_name"
    # back from the details goes to consent, then to the new/existing question
    raw(sid, digits="*")
    assert raw(sid, digits="*")["phase"] == "isNew"
    sid2 = call.start("sim")["session"]
    raw(sid2, digits="3"); raw(sid2, digits="3")  # disability pension
    r = raw(sid2, digits="1")  # yes: new registration
    assert r["phase"] == "elig" and "certificate" in r["say"]


def test_ration_and_ids_accept_any_number():
    from app.extract import extract_field
    for ftype in ("shop", "card"):
        assert extract_field(ftype, "7")["error"] is None
        assert extract_field(ftype, "1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0")["value"] == "12345678901234567890"
        assert extract_field(ftype, "ఏదో")["error"] is not None


def test_understand_endpoint_for_ration_fields():
    r = client.post("/api/understand", json={"step": "field", "field_id": "ration_shop", "lang": "te", "text": "ఏడు"})
    assert r.status_code == 200 and r.json()["field"]["value"] == "7"
    r = client.post("/api/understand", json={"step": "field", "field_id": "ration_card_no", "lang": "te", "text": "okati rendu mudu"})
    assert r.json()["field"]["value"] == "123" and r.json()["field"]["error"] is None


def test_kiosk_screen_never_shows_full_aadhaar():
    sid = call.start("kiosk")["session"]
    s = None
    run(sid, digits="3"); run(sid, digits="2")
    for _ in range(5):
        run(sid, digits="1")
    s = call.get(sid)
    s["field"] = [i for i, f in enumerate(call._fields(s)) if f["type"] == "aadhaar"][0]
    r = run(sid, digits=AADHAAR + "#")
    assert r["field"]["heard"] == "XXXX XXXX 2346" and AADHAAR not in str(r.get("filled"))
