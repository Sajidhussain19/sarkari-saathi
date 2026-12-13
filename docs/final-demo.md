# Sarkari Saathi · Final demo (13 Dec)

**Live site:** https://sarkari-saathi-9hiw.onrender.com · **Code freeze now.** Every push restarts the free server.

## Before judging (10 minutes earlier)

1. Open these tabs: **`/demo` on the projector** (her phone + the shop's live screen on one page), `/kiosk`, `/operator` (shop/office desk).
2. Check the desk shows the 3 samples: two ration families at shop **2104** (#1, #2) and **Lakshmamma's old-age pension** (kiosk, Guntur). If not, the server restarted; reload and they reappear.
3. Phone: on `/call`, **Call me** to a verified number, or use the on-screen keypad. Headset or phone on speaker.
4. Keep the backup video downloaded.

## The 2–3 minute script

**0:00 Problem (20 sec).**
"This is Lakshmamma. She's 68, she speaks Telugu, and she can't read. Every government service assumes she can fill a form. So she depends on someone else, hands strangers her Aadhaar, and for her ration she stands in the line for hours. *Accessing welfare should not depend on your ability to read, type or navigate a form.*"

**0:20 Solution (15 sec).**
"Sarkari Saathi lets her do it by talking: on any basic phone, at a talking kiosk in the office, or on a smartphone. One conversation engine, three channels, in Telugu, Hindi and English."

**0:35 Live: her ration, by phone call (60 sec).** Projector on **`/demo`**: tap the green call button on the phone (or use **Call me** below it for a real call).
- Press **2** (Telugu). Saathi asks: *which application are you here for?* Press **1**: "రేషన్ దరఖాస్తు".
- Say yes, then the 4 answers: shop **"రెండు ఒకటి సున్నా నాలుగు"**, card number (any digits), head of family **"రామయ్య"**, who collects **"లక్ష్మమ్మ"**. Each one is read back; press 1.
- **Point at the right side of `/demo`:** the shop's screen fills as she speaks. *"Every number goes through our own parser, not the AI. Telugu, romanised or English digits all work."*
- The result: **queue number 3, "come today around 4:10 PM"**, and an SMS on a real call. *"Instead of a morning in the line: a number and a time."*

**1:35 Same engine: her pension (40 sec).** On `/kiosk`, choose తెలుగు → **2 · Old-age pension**:
- *"Is this a new registration?"* Yes → *"Are you 60 or older?"* (eligibility only for new registrations).
- Show **one explanation**: say *"IFSC అంటే ఏమిటి?"* (or tap ❓): a plain-language answer.
- Show **one correction**: "fifty" → caught (minimum 60) → "no, sixty-eight" → taken directly.
- *"She finished this earlier at the kiosk."* Open her application from the desk inbox.

**2:15 Human handoff (25 sec).** `/operator` → Lakshmamma's pension:
- Filled and checked, **🆕 New registration**, Aadhaar shown as **last 4 digits only**, English spellings for the portal, the documents checklist, her visit time at MeeSeva Guntur.
- QR / PDF: open `/api/applications/<id>/pdf` from the citizen side (QR → this desk).
- *"The officer verifies the originals and files it on the official portal. We don't replace officials; we remove the barriers in front of them."*

**2:40 Close (20 sec).**
"An elderly citizen should not need someone else just to reach a welfare scheme. With Sarkari Saathi she speaks in her own language and gets it done. Three languages, three channels, one engine. Government services for everyone, even if they cannot read, see, hear or type."

## If something fails (backup plan)

| Failure | Do this |
|---|---|
| Speech misheard | Say "no" at the read-back and repeat, or type digits on the keypad + **#**. Say: "That's why every answer is read back." |
| Mic or venue noise | Kiosk and app: tap the buttons and keypad. The whole flow works without speaking. |
| Real phone call fails | Use `/call` (the same engine in the browser). |
| Sarvam / OpenAI down | Browser voice and our rules run the whole flow. |
| Server asleep or restarted | Reload; samples reseed in seconds. Keep `/operator` open to keep it awake. |
| Everything fails | Play the backup video. |

## Judge questions

| Question | Answer |
|---|---|
| What problem? | Literacy, vision and digital barriers to welfare: people depend on others, share Aadhaar with strangers, and lose days in queues. |
| Who benefits? | Elderly citizens, persons with disabilities, widows, anyone who can't read or type. |
| Why voice? | They can say what they need in their own language, with no form to navigate. Keypad and touch are there for people who can't speak. |
| Different from a chatbot? | One engine across phone, kiosk and app; numbers, Aadhaar, ages and dates checked by our own rules (not the LLM); every answer read back; a human officer files it. |
| Real-world workflow? | Saathi prepares; the MeeSeva or ration-shop officer verifies originals and files on the official portal. We never submit to government systems. |
| Queue time real? | Estimated from bookings on our desk (about 4 minutes per family, shop hours 8–12 and 4–8). A rollout connects to the shop's e-PoS queue. |
| Privacy? | Spoken consent first; Aadhaar last 4 digits only on every screen and in storage; caller number masked; data deleted after 30 days. |
| Is the phone line live? | A Twilio trial calling verified numbers; production needs an Indian number with business KYC. |
| Tested how? | 118 automated tests, including Telugu numbers in every spelling, plus full voice runs in Telugu on the live site. |

## Honest limits

- No sign language; deaf users get large text and touch at the kiosk.
- Queue numbers and times are estimates from our own bookings.
- No real-user study yet; say exactly what you tested today.
- Pensions are delivered at the doorstep in AP/Telangana; registration still needs the office, which is where Saathi helps.
