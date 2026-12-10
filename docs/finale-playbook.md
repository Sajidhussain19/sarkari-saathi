# Sarkari Saathi · Finale playbook (13 Dec, Scaler campus)

## The 60-second opening (Sajid speaks, Vishnu holds the phone)

> "Lakshmamma is 64, a widow in Nalgonda. She has a keypad phone and can't read. The pension exists. She loses it before the counter: a bus ride to hear she's missing a paper, ₹500 to an agent to fill a form, a rejection weeks later because one IFSC letter was wrong.
>
> Sarkari Saathi fixes everything before the counter. She **calls**, any phone, no app, and talks in Telugu. Watch."
>
> *(Vishnu starts the call on /call, presses 2 for Telugu, says "నాకు వృద్ధాప్య పింఛను కావాలి". Let the judges hear 2 or 3 turns: Saathi asks, she answers, Saathi reads it back.)*
>
> "She finishes at home, gets a number and the exact papers to carry. At MeeSeva, the operator scans this QR, and the whole form is already filled and checked. Aadhaar checksum verified, consent recorded, only the last 4 Aadhaar digits stored. The operator files on the existing portal. One visit, no agent, no retyping.
>
> We don't replace the government system or the operator. We remove the wasted trips, the middleman and the rejections. Our ask: a pilot with one MeeSeva centre and a Telugu phone number."

## 3-minute live demo (in this order)

1. **Phone call** (`/call`, Telugu or English): language by key, scheme by voice, 1 yes / 2 no, one "what does that mean?", one correction ("no, it's sixty-eight"), mobile number typed with #. *To keep it short, skip to the end after 3 or 4 fields if judges are rushed: show the transcript toggle instead.*
2. **Counter view**: tap "Open it as the MeeSeva operator". Show copy buttons, English spellings, last-4 Aadhaar note, documents checklist → enter an acknowledgement number → Mark as filed.
3. **Status**: on the home page, check the number: "The MeeSeva centre has filed your application on the government portal."
4. **Smartphone flow** only if asked: show the QR on the done screen and the PDF with the same QR.
5. **/admin** metrics: started → finished, finished by voice alone, prepared by phone call, mistakes caught.

Have one **pre-made application** ready (made the night before on the live site) so step 2 works even if the call has a problem. Write its number on paper.

## Hard questions, short answers

| Question | Answer |
|---|---|
| Why not just go to MeeSeva directly? | They still can. Saathi stops the wasted first trip (not eligible, missing paper), the agent fee and the rejections for typos. The operator's work drops to scan, verify, file. |
| Doesn't the operator do double work? | No retyping: the operator scans and copies validated values. Today they type every field while asking the citizen questions. |
| Widows don't have smartphones. | That's why the main channel is a phone call: any keypad phone, voice or keys for every answer, number by SMS. A family member's phone or an ASHA worker's phone also works. |
| Google can tell eligibility. | Only for people who can read and search. Google gives general rules; Saathi tells *you* in Telugu, lists *your* documents, and prepares the application. |
| Will the government let you plug into their portal? | We don't plug in. The operator files on the existing portal, as today. Later, official APIs with approval: DigiLocker for documents, API Setu or state APIs for status. |
| Data privacy? Aadhaar? | Spoken consent first. Only the last 4 Aadhaar digits are stored; the operator types the full number from the original card. Deleted after 30 days. Operator access code. Pilot adds Indian hosting and a legal review under DPDP and Aadhaar rules. |
| Who pays? | State welfare department per complete application (fewer rejections, less re-verification), MeeSeva / CSC operators (more people per hour), NGO / CSR enrolment drives. The citizen never pays. |
| What does a call cost? | A call is about 5 to 8 minutes; cost is the phone provider's per-minute rate plus speech APIs, a few rupees per application. *(Don't quote an exact figure; we haven't measured it on a live line.)* |
| Is the phone number live? | The phone line is built against the standard webhook format and tested; going live needs a provider account and an Indian number (business KYC). The in-browser phone runs the same engine. |
| Have real users tested it? | Be honest. If you did tests this week, say how many and what broke. If not: "Not yet. That's the first step of the pilot; we measure voice-only completion and first-visit filing." |
| Accuracy? | Read-back on every field, Aadhaar checksum, validated parsing wins over the AI for numbers (we caught the model turning Telugu 62 into 72). 69 automated tests. |
| Why will this scale? | A new scheme is configuration, not code. Same engine for phone and smartphone. Distribution through existing MeeSeva / CSC networks and ASHA / SHG volunteers. |
| Competition? | Portals and CSCs exist; what's missing is a voice-first front door for people who can't read, handing a clean application to the existing counter. |

## Demo-day checklist

- [ ] Headset or earphones **with mic** (the FAQ says the venue is noisy). Test it on the laptop the night before.
- [ ] Chrome, microphone allowed for the site. Phone **hotspot** ready in case the venue Wi-Fi is slow.
- [ ] Open https://sarkari-saathi-9hiw.onrender.com 10 minutes before judging, so the free server is awake. Open `/call`, `/operator` and `/admin` in tabs.
- [ ] One pre-made application number written on paper (see above).
- [ ] Backup: the demo video (https://youtu.be/gO2XiFxe9H8) downloaded to the laptop.
- [ ] Local backup server: `docker compose up --build` on the laptop with the `.env` file (runs at http://localhost:8000; Sarvam and OpenAI still need internet; without it the app uses browser speech, which also needs Chrome online).
- [ ] Laptop charger, extension cord, government photo ID, the RSVP confirmation email and finale ticket on the phone.
- [ ] If judges change the rules for Round 3, keep the core demo: the phone call → counter in under 3 minutes.
