# सरकारी साथी · Sarkari Saathi

**Fill a government welfare form just by speaking, in Hindi, Telugu or English.**

Millions of Indians are entitled to pensions but get stuck at the form: it is long, it is in formal language, and it has to be typed. Sarkari Saathi is a voice assistant that works like a patient helper at the panchayat office. She says what she needs, it asks one simple question at a time, reads every answer back, and produces a correctly filled application with a tracking number.

**Live demo:** https://sarkari-saathi-9hiw.onrender.com (free hosting: the first load after a quiet spell can take about a minute)

Built for the **Scaler × Wispr Flow "India Runs on Voice" hackathon, Round 2**. Theme: *Public infrastructure and civic services*.

## For judges: try it in 2 minutes

1. Open the live demo in **Chrome**: https://sarkari-saathi-9hiw.onrender.com and allow the microphone.
2. Tap **English** and say: *"My husband passed away, I need a pension."* Answer "yes" to the questions. Use fake details.
3. To see mistakes being caught: say only part of a mobile number, or Aadhaar **2345 6789 0123** (one digit off: the check digit catches it), then **2345 6789 0124**.
4. Finish to get a tracking ID and PDF, then open **/admin** to send it back with a reason and see the impact metrics.

Prefer Hindi or Telugu? Tap **हिंदी** and say *"मेरे पति नहीं रहे, मुझे पेंशन चाहिए"*, or **తెలుగు** and *"నాకు వృద్ధాప్య పింఛను కావాలి"* (old-age pension).

## Evidence

| What | Result |
|---|---|
| Understanding layer (numbers in 3 languages, dates, IFSC letters, names, yes/no, intent) | 54 frozen test cases, all passing (`backend/tests`) |
| Full voice runs with a simulated speaker | 3 of 3 complete: Hindi widow pension, Telugu old-age pension, English scheme switch (`e2e/voice_flow_test.py`) |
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

Every paid call has a per-IP rate limit and a daily cap (`RATE_LIMIT_PER_MIN`, `PROVIDER_DAILY_CAP`). If a provider is missing, slow, over the cap or down, the app silently falls back to the free path. The demo never breaks.

## The hero flow (what to try)

Two schemes work end to end: **widow pension** and **old-age pension**.

1. Pick **हिंदी**, **తెలుగు** or **English**.
2. Say *"Mere pati nahi rahe, mujhe pension chahiye"* (or *"నాకు వృద్ధాప్య పింఛను కావాలి"* for the old-age pension).
3. Answer three yes/no eligibility questions. Not eligible for the widow pension? If she is 60 or older, the app offers the old-age pension instead.
4. Answer 10 form questions by voice. Each answer is **read back** and confirmed. Numbers are read digit by digit in groups.
5. Photograph 3 documents (or say "next").
6. Hear the whole form read back. Say "okay" to submit, or say what to change ("naam galat hai").
7. Get a **tracking ID** and a **PDF** of the filled form (Aadhaar and account numbers masked).
8. Share the tracking number on **WhatsApp** in one tap (the link opens the status check).
9. In `/admin`, approve it or send it back with a reason, then tap **Check status**: she hears the result and the reason in her language.
10. `/admin` also shows **live impact metrics**: started → submitted funnel, share finished by voice alone, median time to apply, answers right first time, and which mistakes were caught. Only anonymous session events are recorded, never names or numbers.

### When things go wrong (built in)

| Problem | What the app does |
|---|---|
| Misheard name, number or date | Reads it back and waits for "haan". "Nahi" asks again. Any other reply is treated as a corrected answer. |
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
Browser (React, mobile-first, installable)
  ├─ voice.js   speak(): Sarvam TTS → browser voice      listen(): Sarvam STT (VAD) → browser recogniser
  ├─ App.jsx    conversation state machine: intent → eligibility → fields (ask/confirm) → documents → review → submit
  └─ /admin     officer view
        │  JSON
FastAPI (Python)
  ├─ /api/understand   intent · yes/no · field extraction   (rules first, LLM when available, same validators for both)
  ├─ /api/stt, /api/tts  Sarvam proxy (keys stay on the server, rate-limited, capped)
  ├─ /api/applications   validate → store (SQLite) → tracking ID → status
  └─ /api/applications/{id}/pdf   WeasyPrint + Noto fonts (correct Hindi/Telugu shaping)
```

- `backend/app/extract.py`: offline understanding (number words, dates, IFSC letters, fillers, yes/no, commands)
- `backend/app/providers.py`: Sarvam and OpenAI clients, all fail-safe
- `backend/app/schemes.py`: schemes, eligibility questions, form fields and documents in 3 languages (old-age pension was added as pure config)
- `backend/tests/`: frozen test set (52 cases) for the understanding layer
- `e2e/voice_flow_test.py`: full voice runs with a simulated speaker (Hindi widow pension, Telugu old-age pension, English scheme switch)

Run the tests without Docker:

```bash
cd backend && pip install -r requirements.txt pytest && python -m pytest -q
```

## Honest limits

- The government portal submission is **mocked**: the prototype produces a ready-to-file PDF and a local tracking ID. Real state portals (for example the NSAP / state SSPs) need a partnership or a CSC operator to file.
- Eligibility rules differ by state (age bands, income limits). The questions are config, not code.
- Ration card, PM-Kisan and Ayushman Bharat are recognised but not built yet ("coming soon").
- Telugu speech output in demo mode depends on a Telugu voice being installed on the device. With a Sarvam key it always works.

---

*Independent prototype. Not affiliated with any government department.*
