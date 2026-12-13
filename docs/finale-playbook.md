# Sarkari Saathi · Finale playbook (13 Dec, Scaler campus)

**One line:** Fill any government application by talking. For everyone who cannot read, see, hear or type. By phone call from home, or at a talking kiosk in the office, and it goes straight to the officer's desk.

## Round 1: mentor evaluation (how we are scored and what to show)

Mentors score **build depth 50%** (logic, data and fallbacks beyond the APIs), **live reliability 20%** (they try it themselves, off-script), **voice-first flow 15%**, **user fit 15%**.

1. **30 sec, user and pain:** "People who can't read, see, hear or type wait for someone to fill their form. Saathi lets them do it by talking: phone call or a talking kiosk, straight to the officer's desk."
2. **Hand them the headset:** open `/kiosk`, click **⚙ Under the hood**, and say *"Try it yourself: say anything, give a wrong Aadhaar, say 'I don't know', change your mind."* Off-script is our strength:
   - wrong Aadhaar digit → caught by the check digit (✗ Verhoeff in the panel)
   - "fifty" for the old-age pension → ✗ scheme minimum 60
   - "I don't know" → plain explanation of where to find it
   - "no, it's sixty-eight" → correction taken directly
   - Yes/No buttons and keypad when they don't want to speak
3. **Build depth, point at the panel:** "Every answer shows who decided. Numbers, dates, IFSC and Aadhaar go through our own parser for number words in Telugu, Hindi and English, then validators. The AI is only a fallback for names and intent, and it has to pass the same validators. We caught it turning Telugu 62 into 72. That's why our rules win."
4. **Fallbacks:** "If Sarvam is down it switches to browser speech; if OpenAI is down the rules still run the whole flow; keypad and touch always work; one engine serves phone, kiosk and smartphone."
5. **Officer's desk** (`/operator`): their application is already in the inbox. Open it, copy buttons, English spellings, mark filed.

Keep `/operator` open in a tab all day: it keeps the free server awake. If the server restarts, two sample applications appear in the inbox automatically.

Prizes (updated): 1st ₹7 L + Singapore trip, 2nd ₹5 L, 3rd ₹3 L, 4th–10th ₹1.5 L, 11th–15th ₹90,000. Special awards: **Best UX, Moonshot, Best Use of Voice** (the kiosk is a good fit for Best Use of Voice and Best UX). Interviews: top 3 and special-award winners.

## The 60-second opening (Round 2, the jury, if we make the top 15)

> "Go to any MeeSeva or bank. You'll see the same queue: people waiting for someone educated to fill their form. About 24 crore adults in India can't read, and over 3 crore are blind or have serious vision loss. Every government service assumes they can read and write. So they pay agents, give strangers their Aadhaar number, and come back again and again.
>
> Sarkari Saathi lets them do it themselves, just by talking. From home on any phone, or at a talking kiosk right there in the office queue: every question is spoken in the headphones **and** shown in large text, and they answer by voice, touch or keypad. So it works if you can't read, can't see, can't hear or can't speak. When they finish, the application lands on the officer's desk. The officer verifies the originals in person and files it.
>
> Let me show you."

## Live demo (3 minutes, in this order)

1. **Kiosk** (`/kiosk`, 75 sec). Vishnu wears the headset. Tap **తెలుగు** or **English**, say *"I am blind, I need a pension"* → Disability Pension. Answer 2 questions by voice, then **tap Yes/No** and **use the keypad** for one number ("this is how a deaf or speech-impaired person does it"). Tap **What does it mean?** once. Point at "Your answers" filling up and the Aadhaar shown as XXXX XXXX 2346. If time is short, show the token screen from a session done just before.
2. **Phone call** (`/call`, 45 sec). "Same conversation on any keypad phone, no screen at all." Press 2 for Telugu, say *"నాకు వృద్ధాప్య పింఛను కావాలి"*, answer 2 turns, show the transcript toggle.
3. **Officer's desk** (`/operator`, 45 sec). "Every finished application appears here, live." Open the kiosk one: copy buttons, English spelling of names, documents checklist → enter any acknowledgement number → Mark as filed.
4. **Status** (15 sec). On the home page, check the token: "filed on the government portal".

**Before judging:** finish one kiosk session and one phone call on the live site, so the desk inbox already has applications even if something fails live. Write both token numbers on paper.

## Hard questions, short answers

| Question | Answer |
|---|---|
| Isn't the scope too broad? | The users are broad (can't read, see, hear or type); the product is one engine. Each new form is a configuration file. Three pensions work end to end today; ration card and certificates are next. |
| How does a blind person use it? | Phone call or kiosk headphones: everything is spoken, every answer read back, voice or keypad (the 5 key has a raised dot on most phones). |
| A deaf person? | Kiosk: every question in large text, a visible "listening / speaking" sign, answers by touch, keypad or typing. |
| Someone who can't speak? | Big Yes/No buttons and the keypad. For names, typing or a helper. |
| Why check eligibility at all? | It's a 3-question quick check so nobody makes a wasted trip. Real verification is always in person at the office. |
| Will government let you plug into their portal? | We don't. The officer files on the existing portal, as today. Later, with approval: DigiLocker for documents, state APIs for status. |
| Doesn't the officer do double work? | No retyping: the application arrives filled and checked in their inbox. They verify originals and copy into the portal. |
| Privacy at a shared kiosk? | Spoken consent first. The full Aadhaar number is never shown or stored (last 4 digits); the officer types it from the original card. The screen clears itself after each person. Data deleted after 30 days. |
| ATMs or banking? | We fill bank forms; the bank does the rest. Moving money needs a bank partner, and nobody should ever speak a PIN aloud. Not in scope. |
| Who pays? | State welfare departments per complete application, MeeSeva / CSC centres (faster queues), disability and NGO programmes. The citizen never pays. |
| What does a kiosk cost? | A basic tablet or PC, a headset and a stand per office; the software is the same web app. *(Don't quote a total; we haven't priced a deployment.)* |
| Is the phone number live? | Built against the standard telephony webhook and tested; going live needs a provider account and an Indian number (business KYC). `/call` runs the same engine. |
| Real users? | Be honest. If you tested this week, say how many and what broke. If not: "Not yet. Our pilot starts with a disability organisation and one MeeSeva centre." |
| Accuracy? | Every answer read back; Aadhaar check digit; our rules win over the AI for numbers (we caught the model turning Telugu 62 into 72). 73 automated tests. |
| Competition? | Portals and CSCs exist, but they assume you can read and type. What's missing is a voice-and-touch front door that hands a clean application to the existing counter. |

## Demo-day checklist

- [ ] **Headset with a mic** for the kiosk demo (the venue is noisy). Test on the laptop first.
- [ ] Chrome, microphone allowed for the site; phone **hotspot** ready.
- [ ] Open https://sarkari-saathi-9hiw.onrender.com 10 minutes before judging so the free server is awake; open `/kiosk`, `/call`, `/operator` in tabs.
- [ ] One finished kiosk session and one phone call already on the desk inbox; tokens on paper.
- [ ] Backup: demo video downloaded (https://youtu.be/gO2XiFxe9H8). Note: it shows the older smartphone flow; say so if you play it.
- [ ] Laptop charger, extension cord, government photo ID, RSVP confirmation and finale ticket.
- [ ] If the jury asks for Round 3 changes, keep the core demo: kiosk → desk in under 2 minutes.
