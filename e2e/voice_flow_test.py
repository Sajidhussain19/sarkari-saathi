"""End-to-end test of the VOICE path: a fake SpeechRecognition 'speaks' queued phrases,
exactly like a user talking. Catches bugs the tap/typing path cannot."""
import sys, time
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
LANG = sys.argv[2] if len(sys.argv) > 2 else "hi"
PHRASES = {
    # Hindi widow pension, with a wrong mobile number and a misheard Aadhaar digit (checksum) on the way.
    "hi": ["मेरे पति नहीं रहे मुझे पेंशन चाहिए", "हाँ", "हाँ", "हाँ जी", "हाँ", "हाँ",
           "मेरा नाम कमला देवी है", "हाँ", "रमेश कुमार", "हाँ", "15 मार्च 2024", "हाँ", "पचपन साल", "हाँ",
           "रामपुर", "हाँ", "गया", "हाँ", "987", "98765 43210", "हाँ", "2345 6789 0123", "2345 6789 0124", "हाँ",
           "334567891", "हाँ", "IFSC क्या होता है", "एस बी आई एन ज़ीरो ज़ीरो ज़ीरो एक दो तीन चार", "हाँ", "आगे", "ठीक है", "हाँ"],
    # Telugu old-age pension, with an age below 60 caught and corrected.
    "te": ["నాకు వృద్ధాప్య పింఛను కావాలి", "అవును", "అవును", "అవును", "అవును", "అవును",
           "నా పేరు లక్ష్మమ్మ", "అవును", "వెంకటేశ్వర్లు", "అవును", "యాభై ఐదు", "అరవై ఐదు", "అవును",
           "కొండాపూర్", "అవును", "నల్గొండ", "అవును", "98765 43210", "అవును", "2345 6789 0124", "అవును",
           "334567891", "అవును", "SBIN0001234", "అవును", "ముందుకు", "సరే", "అవును"],
    # English: not a widow -> offered old-age pension -> completes it.
    "en": ["I need a widow pension", "yes", "yes", "no", "yes", "yes", "yes", "yes", "yes",
           "my name is Ram Lal", "yes", "Shyam Lal", "yes", "sixty", "no, it is sixty eight", "yes", "Rampur", "yes", "Gaya", "yes",
           "9876543210", "yes", "234567890124", "yes", "334567891", "yes", "S B I N zero zero zero one two three four", "yes",
           "next", "okay", "yes"],
    # Ration pickup in Telugu: shop number in Telugu words, card number in romanised Telugu.
    "ration": ["ఒకటి", "అవును", "రెండు ఒకటి సున్నా నాలుగు", "అవును",
               "rendu enimidi okati rendu mudu nalugu aidu aaru yedu enimidi tommidi sunna", "అవును",
               "రామయ్య", "అవును", "లక్ష్మమ్మ", "అవును", "సరే"],
    # Existing old-age pensioner: menu 2, "not new" -> no eligibility questions, straight to the details.
    "existing": ["రెండు", "కాదు", "అవును", "లక్ష్మమ్మ", "అవును", "వెంకటయ్య", "అవును", "అరవై ఎనిమిది", "అవును",
                 "కొండాపూర్", "అవును", "గుంటూరు", "అవును", "98765 43210", "అవును", "2341 2341 2346", "అవును",
                 "334567891", "అవును", "SBIN0001234", "అవును", "ముందుకు", "సరే", "అవును"],
}[LANG]

FAKE_SR = """
window.__said = [];
window.speechSynthesis.speak = (u) => setTimeout(() => u.onend && u.onend(), 30);
class FakeSR {
  start() {
    const text = (window.__queue || []).shift();
    this._t = [];
    if (text === undefined) return;               // stays silent: app's own timers must end it
    window.__said.push(text);
    // speak in two chunks with a 1.5 s pause in the middle, like a real person
    const words = text.split(' '); const half = Math.ceil(words.length / 2);
    const a = words.slice(0, half).join(' '), b = words.slice(half).join(' ');
    this._t.push(setTimeout(() => this.onresult && this.onresult({ resultIndex: 0, results: [Object.assign([{ transcript: a }], { isFinal: true })] }), 300));
    if (b) this._t.push(setTimeout(() => this.onresult && this.onresult({ resultIndex: 0, results: [Object.assign([{ transcript: b }], { isFinal: true })] }), 1800));
  }
  stop() { this._t.forEach(clearTimeout); setTimeout(() => this.onend && this.onend(), 10); }
}
window.SpeechRecognition = window.webkitSpeechRecognition = FakeSR;
"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1280, "height": 860})
    pg.add_init_script(FAKE_SR + "\ntry { sessionStorage.setItem('ss.splash', '1') } catch (e) {}")
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(BASE)
    pg.evaluate(f"window.__queue = {PHRASES!r}")
    pg.locator(".lang-native", has_text={"hi": "हिंदी", "te": "తెలుగు", "en": "English", "ration": "తెలుగు", "existing": "తెలుగు"}[LANG]).click()
    t0 = time.time()
    try:
        pg.wait_for_selector(".track-id", timeout=240000)
        print("TRACKING", pg.locator(".track-id").inner_text(), f"in {time.time()-t0:.0f}s")
        pg.wait_for_selector(".handoff img", timeout=5000)
        print("QR shown for the operator handoff")
        pg.wait_for_selector(".visit-card", timeout=5000)
        print("VISIT", pg.locator(".visit-when").inner_text(), "|", pg.locator(".visit-office").inner_text())
        if pg.locator(".queue-no").count():
            print("QUEUE NUMBER", pg.locator(".queue-no").inner_text())
    except Exception as e:
        print("FAILED", e)
        pg.screenshot(path="/tmp/voice_fail.png")
    print("SAID", len(pg.evaluate("window.__said")), "of", len(PHRASES))
    pg.screenshot(path="/tmp/voice_done.png")
    print("ERRORS", errors)
    b.close()
