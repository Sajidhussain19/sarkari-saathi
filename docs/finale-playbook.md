# Sarkari Saathi · Finale playbook (13 Dec, Scaler campus)

**One person, one moment.** Lakshmamma, 68, from a village near Guntur, cannot read. Every month she stands in the ration-shop line for hours, often in the sun, sometimes to be told "come tomorrow". With Sarkari Saathi she **makes one phone call, says four things in Telugu, and hears: "Your number in the queue is 14. Come at 4:40 PM."** Her family's details appear on the shop's screen while she talks.

Pensions still work (and are delivered at the doorstep), so they are backup, not the story.

## The hero demo (90 seconds, both rounds)

Set up: projector on **`/live`**, `/operator` in another tab, phone ready (verified number).

1. **"Meet Lakshmamma."** (10 sec) "She can't read, and the ration line takes her whole morning."
2. **The call** (50 sec). `/call` → **Call me** (or the simulator). Press **2 · Telugu**, say *"నాకు రేషన్ తీసుకోవాలి"*, say yes twice, then:
   - shop number: *"రెండు ఒకటి సున్నా నాలుగు"* (2104)
   - ration card number, one digit at a time (or type it on the keypad + #)
   - head of family: *"రామయ్య"*
   - who will collect: *"లక్ష్మమ్మ"*
   Each answer is read back; press 1. **Point at the projector**: the four answers appear on `/live` as she speaks.
3. **The answer** (15 sec). Saathi says the **queue number and the time**; `/live` shows **"🎫 Queue #3 · Comes today around 4:10 PM · 🏪 Ration shop No. 2104"**. An SMS carries the same.
4. **The shop's desk** (15 sec). `/operator`: families listed **in queue order with their times**. "The dealer knows who is coming when; nobody waits in the sun."

Line to end on: **"Four answers by voice. A number and a time instead of a morning in the line."**

**Honest framing:** the queue number and time are estimated from the bookings on our desk (about 4 minutes per family, shop hours 8–12 and 4–8). A real rollout plugs into the shop's e-PoS queue.

## Round 1: mentor evaluation

Scores: **build depth 50%**, **live reliability 20%** (off-script), **voice-first 15%**, **user fit 15%**.

1. Do the hero demo above (90 sec).
2. **Hand them control** for off-script testing: give them the `/kiosk` headset, or the phone. Keep `/live` on screen so they *see* what the engine decides:
   - wrong Aadhaar digit → caught (Verhoeff check)
   - "fifty" for old-age pension → caught (scheme minimum 60)
   - "I don't know" → plain explanation
   - "no, it's sixty-eight" → correction taken directly
   - keypad / Yes-No touch when they don't want to speak (deaf or speech-impaired users)
3. **Build depth:** point at the "Heard" line on `/live` and **⚙ Under the hood** on the kiosk. "Our own parser for number words in Telugu, Hindi and English, then validators. The AI is a fallback for names and intent and must pass the same checks. We caught it turning Telugu 62 into 72, so our rules win for numbers." One engine drives the phone, kiosk and smartphone. 84 automated tests.
4. **Fallbacks:** Sarvam down → browser speech; OpenAI down → rules run the whole flow; keypad and touch always work.

**Built during today's sprint:** ration pickup token with queue number and time (call, kiosk, app, shop desk), the live screen (`/live`), status check by phone (press 9), centre + visit time for other forms, the installable mobile app, and Telugu numbers in every spelling.

## The 60-second opening (Round 2 jury, if top 15)

> "This is Lakshmamma. She's 68 and she can't read. To get her pension she pays an agent, hands a stranger her Aadhaar, and comes back again and again. About 24 crore adults in India can't read, and over 3 crore are blind or have serious vision loss. Every government form assumes they can read and type.
>
> With Sarkari Saathi, she makes one phone call. She answers in Telugu, and her form fills itself on the officer's screen while she talks. The officer still checks her originals in person and files it, exactly as today, but in two minutes instead of twenty, with no agent.
>
> Let me show you."

Then the hero demo.

## Honest limits (say them before they're found)

- **Deaf users:** large text and touch at the kiosk, but no sign language yet.
- **Live today:** widow, old-age and disability pensions. Ration card, PM-Kisan and Ayushman are next.
- **Phone line:** a Twilio trial that only calls verified numbers; production needs an Indian number with business KYC.
- **Users:** say exactly what testing you did today, with numbers. If none: "Not yet. Our pilot starts with one MeeSeva centre and a disability organisation."

## Hard questions, short answers

| Question | Answer |
|---|---|
| How does it reach the government? | We don't touch government systems. The citizen talks to Saathi; the office gets a checked application on its desk screen; the officer verifies originals and files it on the existing portal. Later, with approval: DigiLocker and state status APIs. |
| Doesn't the officer do double work? | No retyping. It arrives filled and checked, with copy buttons and English spellings. Verification stays human. |
| Isn't the scope too broad? | One user: people who can't read or see. One engine; each new form is a configuration file. |
| How does a blind person follow up? | Same phone number: press 9, give the token, hear the status in their language. |
| A deaf person? | Kiosk: every question in large text, answers by touch, keypad or typing. |
| Privacy? | Spoken consent first. The full Aadhaar is never shown or stored (last 4 only), even on the live screen. The caller's number is masked. Data deleted after 30 days. |
| Accuracy? | Every answer is read back for a yes/no; Aadhaar check digit; rules over AI for numbers. 84 automated tests. |
| Who pays? | State welfare departments per completed application, MeeSeva / CSC centres (shorter queues), disability and NGO programmes. The citizen never pays. |
| Cost per application? | Only quote measured numbers (Sarvam + Twilio minutes from today's test calls). Otherwise: "We'll measure it in the pilot." |
| Competition? | Portals and CSCs assume you can read and type. What's missing is a voice front door that hands a clean application to the existing counter. |
| ATMs / banking? | Out of scope: moving money needs a bank, and nobody should speak a PIN aloud. |

## Demo-day checklist

- [ ] **Test the real call** on a verified number. The trial plays an English Twilio message first; press a key when asked. Decide: live call, or `/call` simulator.
- [ ] Projector / screen-share tab on **`/live`**; `/operator` open in another tab (it also keeps the free server awake).
- [ ] Do one full call and one status check before judging, and write the token on paper.
- [ ] Headset with mic for the kiosk; phone on speaker for the call; hotspot ready.
- [ ] Backup: the kiosk demo video (2:24), downloaded offline.
- [ ] **Roles:** one person tells Lakshmamma's story; the other makes the call and drives the screens. Rehearse twice.
- [ ] **Code freeze** an hour before evaluation: every push restarts the server.
