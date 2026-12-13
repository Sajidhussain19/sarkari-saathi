# सरकारी साथी · Sarkari Saathi

**Fill any government application by talking. For everyone who cannot read, see, hear or type.**

Every government office has the same queue: people waiting for someone educated to fill their form. About 24 crore adults in India cannot read (Census 2011) and over 3 crore are blind or have serious vision loss (national survey 2015-19). They pay agents, tell strangers their Aadhaar number, and come back again and again.

Sarkari Saathi lets them apply on their own, in Telugu, Hindi or English:

- **📞 Phone call from home.** Any phone, no app, no screen. Voice or keypad for every answer.
- **🎧 Talking kiosk at the office.** A screen with headphones in the queue. Every question is spoken *and* shown in large text; answer by voice, touch, keypad or typing. Works for people who cannot read, see, hear or speak.
- **📱 Smartphone.** The same conversation with document photos, a QR code and a PDF.

Every finished application lands in the **officer's desk inbox** (MeeSeva / CSC). The officer verifies the original papers in person, files it on the official portal and records the acknowledgement; the citizen's status check then says it was filed. Saathi prepares, the office verifies.

```
Phone call ─┐
Kiosk ──────┼──►  one conversation engine  ──►  officer's desk inbox  ──►  verified in person, filed on the portal
Smartphone ─┘     (voice · keypad · touch)                                   └─► status back to the citizen
```

Working today: **ration queue tokens and widow, old-age and disability pensions**. Each new form is configuration, not code.

**Live demo:** https://sarkari-saathi-9hiw.onrender.com (free hosting: the first load after a quiet spell can take about a minute)

Built for the **Scaler × Wispr Flow "India Runs on Voice" hackathon** (finalist, Round 3). Theme: *Public infrastructure and civic services*.

## For judges: try it in 3 minutes

0. **Ration queue demo** — open [/kiosk](https://sarkari-saathi-9hiw.onrender.com/kiosk) and [/live](https://sarkari-saathi-9hiw.onrender.com/live) side by side. Choose English, select ration application and consent. Try fictional shop 999, card 1234567890 and Demo Test for both names. Confirm each answer, then look up the token at /operator. The time is an estimate. Card checks are local format checks only. No government identity or entitlement verification takes place.

Use fictional information only. Set OPERATOR_TOKEN and ADMIN_TOKEN in the hosting environment to restrict desk and admin access. Without credentials the demo remains public.

1. **Talking kiosk:** open https://sarkari-saathi-9hiw.onrender.com/kiosk, tap a language, say *"I am blind, I need a pension"*, then answer by voice or by tapping Yes/No and the keypad. The token appears at the end, and the application shows up at once in **/operator**.
1. **Call Saathi** (no screen needed): open https://sarkari-saathi-9hiw.onrender.com/call in **Chrome**, press the green button, press **3** for English and say *"I need an old-age pension."* Answer by voice or keypad (1 = yes, 2 = no, numbers + #). Ask *"what does that mean?"* at any question; say *"no, it's sixty-two"* to correct an answer.
2. At the end, tap **Open it as the MeeSeva operator**: the counter view shows the whole form ready to copy into the portal. Tick the original papers, enter any acknowledgement number, **Mark as filed**.
3. Or use the **smartphone flow** at https://sarkari-saathi-9hiw.onrender.com: tap **English** and say *"My husband passed away, I need a pension."* Try Aadhaar **2345 6789 0123** (one digit off: the checksum catches it), then **2345 6789 0124**. Finish to get the number, the QR for the operator and the PDF.
4. **/admin** shows the impact metrics (funnel, voice-only completion, phone-call share, mistakes caught).

Prefer Hindi or Telugu? Tap **हिंदी** and say *"मेरे पति नहीं रहे, मुझे पेंशन चाहिए"*, or **తెలుగు** and *"నాకు వృద్ధాప్య పింఛను కావాలి"* (old-age pension).

## Evidence

| What | Result |
|---|---|
| Automated tests | 73 passing (incl. a full kiosk session for the disability pension and the officer's desk inbox): understanding layer, whole phone calls in Hindi / Telugu / English (voice and keypad only), consent, help, corrections, Aadhaar masking, operator handoff, phone webhook (`backend/tests`) |
| Full voice runs in a real browser with a simulated speaker | 3 of 3 complete: Hindi widow pension, Telugu old-age pension, English scheme switch with a spoken correction (`e2e/voice_flow_test.py`) |
| Phone simulator, browser run | complete call: language by keypad, mobile number typed with #, "what does that mean?", application ready for the counter |
| Mistakes caught in those runs | short mobile number, misheard Aadhaar digit, age below the scheme limit |
| One spoken answer on the live app (hear → understand → speak back) | median **3.4 s** over 7 runs, measured from a US server to the app in Singapore |
| Accuracy fix found in testing | the model once turned Telugu "అరవై రెండు" (62) into 72; validated parsing now wins for all numbers |

## Quick start (one command)

```bash
docker compose up --build
```

Open **http://localhost:8000**. That's it. No keys are needed. The app runs in **demo mode** with the browser's own speech engine and offline understanding.

- Use **Chrome or Edge** for voice input (they include speech recognition).
- Officer view: **http://localhost:8000/admin**

### Optional: better voices and understanding

```bash
cp .env.example .env   # then put your keys in .env
docker compose up --build
```

| Variable | What it turns on | Without it |
|---|---|---|
| `SARVAM_API_KEY` | Sarvam AI speech-to-text (handles Hinglish and Tenglish) and natural Indian voices | Browser speech recognition and browser voices |
| `OPENAI_API_KEY` | AI understanding of messy answers, names transliterated to English for the PDF | Offline rule-based parser (Hindi, Telugu, English number words, dates, IFSC letters) |
| `ADMIN_TOKEN` | Protects `/admin` (open it as `/admin?token=…`) | Officer view is open (fine for a demo) |
| `OPERATOR_TOKEN` | Access code for the MeeSeva / CSC counter view `/operator` | Counter view is open (fine for a demo; set it for any real pilot) |
| `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM` | A real phone number (see below) and an SMS with the application number | Phone simulator at `/call` only |
| `RETENTION_DAYS` | How long applications are kept (default 30) | 30 days |

Every paid call has a per-IP rate limit and a daily cap (`RATE_LIMIT_PER_MIN`, `PROVIDER_DAILY_CAP`). If a provider is missing, slow, over the cap or down, the app silently falls back to the free path. The demo never breaks.

### A real phone number

The phone line runs the same engine as `/call`. With a Twilio number (or any provider that accepts TwiML-style webhooks):

1. Set `SARVAM_API_KEY`, `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM` and `PUBLIC_URL` (for example `https://sarkari-saathi-9hiw.onrender.com`).
2. In the number's voice settings, set **A call comes in** → Webhook → `POST {PUBLIC_URL}/api/call/twilio/voice`.
3. Call it. Saathi speaks with Sarvam's Indian voices; keys are read with `<Gather>`, speech is recorded after a beep and transcribed with Sarvam. At the end the caller gets the number by SMS.

For India, a local number on Exotel, Plivo or Knowlarity is the production choice (Indian numbers need business KYC); the webhook shape is the same.

## The two channels

**Phone call (`/call`, or a real number).** Language by voice or key 1/2/3 → what you need → three yes/no eligibility questions → consent → each field asked and read back → document list → application number read out twice (and sent by SMS on a real line). Keys work everywhere: 1 yes, 2 no, numbers + #, 0 hear again, * back.

**Smartphone (`/`).** The same conversation with a live form on screen, document photos and a QR code for the counter.

**At the counter (`/operator`).** Scan the QR or type the number → every field ready to copy (names also in English spelling) → tick the original documents → file on the official portal → record its acknowledgement number. The citizen's status check then says it was filed.

## The smartphone flow in detail

Two schemes work end to end: **widow pension** and **old-age pension**.

1. Pick **हिंदी**, **తెలుగు** or **English**.
2. Say *"Mere pati nahi rahe, mujhe pension chahiye"* (or *"నాకు వృద్ధాప్య పింఛను కావాలి"* for the old-age pension).
3. Answer three yes/no eligibility questions. Not eligible for the widow pension? If she is 60 or older, the app offers the old-age pension instead.
4. Agree to share the details (what is collected, who sees it, deleted after 30 days, full Aadhaar never kept).
5. Answer 10 form questions by voice. Ask "IFSC kya hai?" / "ఆధార్ అంటే ఏమిటి?" / "what does that mean?" for a plain explanation. Each answer is **read back** and confirmed. Numbers are read digit by digit in groups.
6. Photograph 3 documents (or say "next").
7. Hear the whole form read back. Say "okay" to finish, or say what to change ("naam galat hai").
8. Get an **application number**, a **QR code for the operator** and a **PDF** (with the same QR).
9. Share the number on **WhatsApp** in one tap (the link opens the status check).
10. The MeeSeva operator files it; in `/admin` the department can approve it or send it back with a reason. **Check status** reads the result aloud in her language.
11. `/admin` also shows **live impact metrics**: started → submitted funnel, share finished by voice alone, median time to apply, answers right first time, and which mistakes were caught. Only anonymous session events are recorded, never names or numbers.

### When things go wrong (built in)

| Problem | What the app does |
|---|---|
| Misheard name, number or date | Reads it back and waits for "haan". "Nahi" asks again; "nahi, baasath" takes the correction straight away. Any other reply is treated as a corrected answer. |
| She doesn't know what a question means | "IFSC kya hai?", "ఆధార్ అంటే ఏమిటి?", "what does that mean?" → a plain explanation of where to find it, then the question again |
| No smartphone, can't read | Call from any phone: voice or keypad for every answer, nothing on a screen |
| Invalid number | Validates Aadhaar (12 digits, cannot start with 0/1), mobile (10 digits, starts 6 to 9), IFSC (`AAAA0XXXXXX`), account (9 to 18 digits) and explains the format in her language |
| One Aadhaar digit misheard | Checks the Aadhaar **Verhoeff checksum**, so a single wrong or swapped digit is caught before submission |
| AI guesses a number wrong | For numbers, dates and codes the deterministic, validated parser wins; the AI is only a fallback (it once turned Telugu "అరవై రెండు", 62, into 72) |
| Age below the scheme limit | Caught on the age field (18+ widow, 60+ old-age) with a chance to correct a mishearing |
| Noise or silence | "I could not hear that clearly." After 2 tries it stops auto-listening and shows a big keypad or text box **for that field only** |
| Mixed languages | Number words in Hindi, Telugu and English, Devanagari and Telugu digits, Hinglish fillers ("mera naam … hai") all understood |
| She wants to go back or hear again | Say "wapas" / "dobara" (or వెనక్కి / మళ్ళీ) at any point |
| Dropped connection | Progress is saved on the phone after every answer, and can be resumed |
| Provider outage | Falls back to free browser speech and offline parsing |

## Architecture

```
Any phone ──► phone line (TwiML webhook) ─┐            Browser (React, mobile-first)
                                          │              ├─ /        smartphone flow (voice + live form + QR)
                                          │              ├─ /call    phone simulator (same engine as the phone line)
                                          │              ├─ /operator MeeSeva / CSC counter
                                          │              └─ /admin   department view + impact metrics
FastAPI (Python)  ◄───────────────────────┴──────────────────┘
  ├─ call.py        phone conversation engine (text in/out; voice + keypad; consent; help; corrections)
  ├─ telephony.py   /api/call/twilio/*: Sarvam TTS → <Play>, <Gather> keys, <Record> → Sarvam STT, SMS
  ├─ nlu.py         /api/understand: rules first, LLM fallback, same validators for both
  ├─ /api/stt, /api/tts       Sarvam proxy (keys stay on the server, rate-limited, capped)
  ├─ /api/applications        validate → consent → store (SQLite, Aadhaar last 4 only, 30-day retention)
  ├─ /api/operator/*          open by number/QR, documents, mark filed with portal reference, send back
  └─ /api/applications/{id}/pdf  WeasyPrint + Noto fonts, QR for the operator
```

- `backend/app/extract.py`: offline understanding (number words, dates, IFSC letters, fillers, yes/no, commands)
- `backend/app/providers.py`: Sarvam and OpenAI clients, all fail-safe
- `backend/app/schemes.py`: schemes, eligibility questions, form fields and documents in 3 languages (old-age pension was added as pure config)
- `backend/app/call.py`, `call_text.py`, `telephony.py`: the phone-call channel
- `frontend/src/Kiosk.jsx`: the talking kiosk (screen + headphones)
- `backend/tests/`: 73 tests (understanding layer, whole calls, operator handoff, webhook)
- `e2e/voice_flow_test.py`: full voice runs with a simulated speaker (Hindi widow pension, Telugu old-age pension, English scheme switch)

Run the tests without Docker:

```bash
cd backend && pip install -r requirements.txt pytest && python -m pytest -q
```

## Honest limits

- Sarkari Saathi **does not file on government portals itself**, by design: the MeeSeva / CSC operator files it and records the portal's acknowledgement number. Direct integration (DigiLocker for documents, API Setu or state APIs for status) needs partner approval and is the next step, not built.
- The real phone line is built and tested against the webhook format, but needs a provider account and number to go live; the finale demo uses the `/call` simulator, which runs the same engine.
- Data protection: consent, last-4 Aadhaar and 30-day retention are in place; a real pilot also needs hosting in an Indian region, operator logins and a legal review under the DPDP Act and Aadhaar rules.
- Eligibility rules differ by state (age bands, income limits). The questions are config, not code.
- Ration card, PM-Kisan and Ayushman Bharat are recognised but not built yet ("coming soon").
- Telugu speech output in demo mode depends on a Telugu voice being installed on the device. With a Sarvam key it always works.

---

*Independent prototype. Not affiliated with any government department.*
