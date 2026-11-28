"""End-to-end test of the VOICE path: a fake SpeechRecognition 'speaks' queued phrases,
exactly like a user talking. Catches bugs the tap/typing path cannot."""
import sys, time
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
LANG = sys.argv[2] if len(sys.argv) > 2 else "hi"
PHRASES = {
    "hi": ["मेरे पति नहीं रहे मुझे पेंशन चाहिए", "हाँ", "हाँ", "हाँ जी", "हाँ",
           "मेरा नाम कमला देवी है", "हाँ", "रमेश कुमार", "हाँ", "15 मार्च 2024", "हाँ", "पचपन साल", "हाँ",
           "रामपुर", "हाँ", "गया", "हाँ", "987", "98765 43210", "हाँ", "2345 6789 0123", "हाँ",
           "334567891", "हाँ", "एस बी आई एन ज़ीरो ज़ीरो ज़ीरो एक दो तीन चार", "हाँ", "आगे", "ठीक है"],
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
    pg.add_init_script(FAKE_SR)
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(BASE)
    pg.evaluate(f"window.__queue = {PHRASES!r}")
    pg.get_by_text("हिंदी" if LANG == "hi" else "English").click()
    t0 = time.time()
    try:
        pg.wait_for_selector(".track-id", timeout=240000)
        print("TRACKING", pg.locator(".track-id").inner_text(), f"in {time.time()-t0:.0f}s")
    except Exception as e:
        print("FAILED", e)
        pg.screenshot(path="/tmp/voice_fail.png")
    print("SAID", len(pg.evaluate("window.__said")), "of", len(PHRASES))
    pg.screenshot(path="/tmp/voice_done.png")
    print("ERRORS", errors)
    b.close()
