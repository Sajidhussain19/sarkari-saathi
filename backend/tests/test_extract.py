"""Frozen test set for the rule-based understanding layer (no keys needed)."""
from datetime import date

import pytest

from app.extract import detect_command, detect_intent, extract_field, parse_yes_no

TODAY = date(2026, 11, 28)


@pytest.mark.parametrize("text,scheme", [
    ("mere pati nahi rahe, mujhe pension chahiye", "widow_pension"),
    ("मेरे पति की मृत्यु हो गई, मुझे विधवा पेंशन चाहिए", "widow_pension"),
    ("నా భర్త చనిపోయారు, పింఛను కావాలి", "widow_pension"),
    ("I am a widow and need pension", "widow_pension"),
    ("mujhe ration card banwana hai", "ration_card"),
    ("बुढ़ापा पेंशन चाहिए", "old_age_pension"),
    ("budhape ki pension chahiye", "old_age_pension"),
    ("నాకు వృద్ధాప్య పింఛను కావాలి", "old_age_pension"),
    ("pension chahiye", "widow_pension"),
    ("aaj mausam kaisa hai", None),
])
def test_intent(text, scheme):
    assert detect_intent(text)["scheme"] == scheme


@pytest.mark.parametrize("text,ans", [
    ("haan ji", True), ("हाँ सही है", True), ("అవును", True), ("yes", True), ("theek hai", True),
    ("nahi", False), ("जी नहीं", False), ("కాదు", False), ("galat hai", False), ("umm", None),
])
def test_yes_no(text, ans):
    assert parse_yes_no(text) is ans


@pytest.mark.parametrize("text,cmd", [
    ("wapas jao", "back"), ("दोबारा बोलिए", "repeat"), ("samajh nahi aaya", "help"), ("मेरा नाम कमला", None),
])
def test_commands(text, cmd):
    assert detect_command(text) == cmd


@pytest.mark.parametrize("ftype,text,value", [
    ("name", "mera naam kamla devi hai", "Kamla Devi"),
    ("name", "मेरा नाम कमला देवी है", "कमला देवी"),
    ("name", "My name is Lakshmi Reddy", "Lakshmi Reddy"),
    ("name", "నా పేరు లక్ష్మి", "లక్ష్మి"),
    ("name", "నా పేరు లక్ష్మి దేవి అండి", "లక్ష్మి దేవి"),
    ("name", "नमस्ते जी, मेरा नाम तो कमला देवी है", "कमला देवी"),
    ("age", "pachpan saal", "55"),
    ("age", "मेरी उम्र बासठ साल है", "62"),
    ("age", "I am 58 years old", "58"),
    ("age", "అరవై రెండు ఏళ్ళు", "62"),
    ("date", "15 March 2024", "2024-03-15"),
    ("date", "पंद्रह मार्च दो हज़ार चौबीस", "2024-03-15"),
    ("date", "15/03/2024", "2024-03-15"),
    ("date", "2 జనవరి 2023", "2023-01-02"),
    ("phone", "nine eight seven six five four three two one zero", "9876543210"),
    ("phone", "+91 98765 43210", "9876543210"),
    ("phone", "नौ आठ सात छह पांच चार तीन दो एक शून्य", "9876543210"),
    ("aadhaar", "2345 6789 0124", "234567890124"),
    ("account", "double three four five six seven eight nine one", "334567891"),
    ("ifsc", "S B I N zero zero zero one two three four", "SBIN0001234"),
    ("ifsc", "एस बी आई एन ज़ीरो ज़ीरो ज़ीरो एक दो तीन चार", "SBIN0001234"),
    ("ifsc", "sbin 0001234", "SBIN0001234"),
    ("text", "main rampur gaon mein rehti hoon", "Rampur"),
])
def test_fields(ftype, text, value):
    res = extract_field(ftype, text, today=TODAY)
    assert res["value"] == value
    assert res["error"] is None


@pytest.mark.parametrize("ftype,text,err", [
    ("phone", "12345", "bad_phone"),
    ("aadhaar", "1234 5678 9012", "bad_aadhaar_start"),   # cannot start with 1
    ("aadhaar", "2345 6789", "bad_aadhaar"),
    ("aadhaar", "2345 6789 0123", "bad_aadhaar_check"),  # one digit misheard: checksum fails
    ("ifsc", "S B I N 1234", "bad_ifsc"),
    ("age", "paanch", "bad_age"),
    ("date", "15 March 2030", "bad_date"),          # future
])
def test_rejects(ftype, text, err):
    res = extract_field(ftype, text, today=TODAY)
    assert res["error"] in (err, "empty")
