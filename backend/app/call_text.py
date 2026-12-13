"""What Sarkari Saathi says on a phone call, in Hindi (hi), Telugu (te) and English (en).

Written for the ear: short sentences, the keypad as a backup for every answer,
and nothing that needs a screen. Callers may use any basic phone.
"""
from __future__ import annotations

MENU = (
    "नमस्ते, सरकारी साथी में आपका स्वागत है। हिंदी के लिए एक दबाइए, या हिंदी बोलिए। "
    "తెలుగు కోసం రెండు నొక్కండి, లేదా తెలుగు అనండి. "
    "For English, press three, or say English."
)

T = {
    # First question after the language: which application are you here for? (a menu, by key, touch or voice)
    "welcome": {
        "hi": "मैं सरकारी साथी हूँ। आप किस आवेदन के लिए आए हैं? राशन आवेदन के लिए एक दबाइए। वृद्धावस्था पेंशन के लिए दो। "
              "दिव्यांग पेंशन के लिए तीन। विधवा पेंशन के लिए चार। पहले किया आवेदन देखने के लिए नौ। या बस बोलिए। "
              "दोबारा सुनने के लिए शून्य, पीछे जाने के लिए स्टार।",
        "te": "నేను సర్కారీ సాథీని. మీరు ఏ దరఖాస్తు కోసం వచ్చారు? రేషన్ దరఖాస్తు కోసం ఒకటి నొక్కండి. వృద్ధాప్య పింఛను కోసం రెండు. "
              "దివ్యాంగుల పింఛను కోసం మూడు. వితంతు పింఛను కోసం నాలుగు. ఇదివరకు చేసిన దరఖాస్తు చూడటానికి తొమ్మిది. లేదా చెప్పండి. "
              "మళ్ళీ వినడానికి సున్నా, వెనక్కి వెళ్ళడానికి స్టార్.",
        "en": "I am Sarkari Saathi. Which application are you here for? For a ration application, press one. Old-age pension, press two. "
              "Disability pension, press three. Widow pension, press four. To check an earlier application, press nine. Or just say it. "
              "Press zero to hear again, and star to go back.",
    },
    # Kiosk at the office: screen + headphones. Same menu, as big buttons.
    "welcomeKiosk": {
        "hi": "नमस्ते, मैं सरकारी साथी हूँ। आप किस आवेदन के लिए आए हैं? स्क्रीन पर दबाइए या बोलिए: राशन आवेदन, वृद्धावस्था पेंशन, दिव्यांग पेंशन, या विधवा पेंशन।",
        "te": "నమస్తే, నేను సర్కారీ సాథీని. మీరు ఏ దరఖాస్తు కోసం వచ్చారు? స్క్రీన్‌పై నొక్కండి లేదా చెప్పండి: రేషన్ దరఖాస్తు, వృద్ధాప్య పింఛను, దివ్యాంగుల పింఛను, లేదా వితంతు పింఛను.",
        "en": "Hello, I am Sarkari Saathi. Which application are you here for? Tap it on the screen or say it: ration application, old-age pension, disability pension, or widow pension.",
    },
    # Said as soon as the person picks a service from the menu.
    "chosen": {
        "hi": "{s}।", "te": "{s}.", "en": "{s}.",
    },
    "yesTouch": {
        "hi": "हाँ या ना बोलिए, या स्क्रीन पर दबाइए।", "te": "అవును లేదా కాదు అనండి, లేదా స్క్రీన్‌పై నొక్కండి.", "en": "Say yes or no, or tap it on the screen.",
    },
    "numTouch": {
        "hi": "बोलिए, या स्क्रीन पर नंबर दबाइए।", "te": "చెప్పండి, లేదా స్క్రీన్‌పై నంబర్ నొక్కండి.", "en": "Say it, or type it on the screen.",
    },
    "doneKiosk": {
        "hi": "हो गया! आपका आवेदन अधिकारी की डेस्क पर भेज दिया गया है। आपका टोकन नंबर है: {id}। अपने असली कागज़ लेकर काउंटर पर जाइए: {list}। किसी एजेंट को पैसे मत दीजिए। धन्यवाद!",
        "te": "అయిపోయింది! మీ దరఖాస్తు అధికారి డెస్క్‌కు పంపబడింది. మీ టోకెన్ నంబర్: {id}. మీ అసలు పత్రాలతో కౌంటర్‌కు వెళ్ళండి: {list}. ఏ ఏజెంట్‌కూ డబ్బు ఇవ్వకండి. ధన్యవాదాలు!",
        "en": "Done! Your application has been sent to the officer's desk. Your token number is: {id}. Please go to the counter with your original papers: {list}. Do not pay any agent. Thank you!",
    },
    "beep": {
        "hi": "बीप के बाद बोलिए।", "te": "బీప్ తర్వాత మాట్లాడండి.", "en": "Speak after the beep.",
    },
    "yesKeys": {
        "hi": "हाँ के लिए एक, ना के लिए दो दबाइए, या बोलिए।",
        "te": "అవును అయితే ఒకటి, కాదు అయితే రెండు నొక్కండి, లేదా చెప్పండి.",
        "en": "Press one for yes and two for no, or just say it.",
    },
    "numKeys": {
        "hi": "बोलिए, या बटन से नंबर दबाकर आख़िर में हैश दबाइए।",
        "te": "చెప్పండి, లేదా బటన్లతో నంబర్ నొక్కి చివర్లో హ్యాష్ నొక్కండి.",
        "en": "Say it, or type it on the keypad and press hash at the end.",
    },
    "intentUnknown": {
        "hi": "माफ़ कीजिए, समझ नहीं पाई। राशन आवेदन के लिए एक, वृद्धावस्था पेंशन दो, दिव्यांग पेंशन तीन, विधवा पेंशन चार दबाइए, या बोलिए।",
        "te": "క్షమించండి, అర్థం కాలేదు. రేషన్ దరఖాస్తు కోసం ఒకటి, వృద్ధాప్య పింఛను రెండు, దివ్యాంగుల పింఛను మూడు, వితంతు పింఛను నాలుగు నొక్కండి, లేదా చెప్పండి.",
        "en": "Sorry, I did not get that. For a ration application press one, old-age pension two, disability pension three, widow pension four, or say it.",
    },
    "comingSoon": {
        "hi": "{s} जल्द आ रहा है। अभी मैं राशन टोकन और दिव्यांग, वृद्धावस्था, विधवा पेंशन में मदद कर सकती हूँ। आपको कौन सी चाहिए?",
        "te": "{s} త్వరలో వస్తుంది. ప్రస్తుతం రేషన్ టోకెన్, దివ్యాంగుల, వృద్ధాప్య, వితంతు పింఛనులో సహాయం చేయగలను. మీకు ఏది కావాలి?",
        "en": "{s} is coming soon. Right now I can help with ration pickup tokens and the disability, old-age and widow pensions. Which one do you need?",
    },
    "confirmScheme": {
        "hi": "आपने {s} चुना है, सही?",
        "te": "మీరు {s} ఎంచుకున్నారు, సరేనా?",
        "en": "You chose the {s}, right?",
    },
    "eligIntro": {
        "hi": "पहले तीन छोटे सवाल।", "te": "ముందు మూడు చిన్న ప్రశ్నలు.", "en": "First, three quick questions.",
    },
    "offerOldAge": {
        "hi": "लेकिन अगर आपकी उम्र साठ साल या उससे ज़्यादा है, तो मैं वृद्धावस्था पेंशन का फ़ॉर्म भर सकती हूँ। क्या आपकी उम्र साठ साल या ज़्यादा है?",
        "te": "కానీ మీ వయస్సు అరవై లేదా అంతకంటే ఎక్కువ అయితే, వృద్ధాప్య పింఛను ఫారం నింపగలను. మీ వయస్సు అరవై లేదా ఎక్కువా?",
        "en": "But if you are sixty or older, I can fill the old-age pension form instead. Are you sixty or older?",
    },
    "eligFail": {
        "hi": "माफ़ कीजिए, अभी आप इस योजना के लिए योग्य नहीं लगते। ज़्यादा जानकारी के लिए पंचायत या मी-सेवा केंद्र पर पूछिए। फ़ोन करने के लिए धन्यवाद।",
        "te": "క్షమించండి, ప్రస్తుతం మీరు ఈ పథకానికి అర్హులుగా కనిపించడం లేదు. మరింత సమాచారం కోసం పంచాయతీ లేదా మీసేవ కేంద్రంలో అడగండి. ఫోన్ చేసినందుకు ధన్యవాదాలు.",
        "en": "Sorry, you do not seem eligible for this scheme right now. Please ask at the panchayat or MeeSeva centre for more help. Thank you for calling.",
    },
    "consent": {
        "hi": "बहुत अच्छा, आप योग्य लगते हैं। फ़ॉर्म के लिए मैं आपका नाम, आधार और बैंक की जानकारी पूछूँगी। यह जानकारी सिर्फ़ इसी आवेदन के लिए है, "
              "सिर्फ़ मी-सेवा केंद्र के ऑपरेटर को दिखेगी, और तीस दिन बाद मिटा दी जाएगी। आधार का पूरा नंबर हम नहीं रखते। क्या आप सहमत हैं?",
        "te": "చాలా బాగుంది, మీరు అర్హులుగా కనిపిస్తున్నారు. ఫారం కోసం మీ పేరు, ఆధార్, బ్యాంక్ వివరాలు అడుగుతాను. ఈ వివరాలు ఈ దరఖాస్తుకు మాత్రమే, "
              "మీసేవ కేంద్రం ఆపరేటర్‌కు మాత్రమే కనిపిస్తాయి, ముప్పై రోజుల తర్వాత తొలగిస్తాం. పూర్తి ఆధార్ నంబర్ మేము దాచుకోము. మీరు అంగీకరిస్తారా?",
        "en": "Great, you look eligible. For the form I will ask your name, Aadhaar and bank details. They are used only for this application, "
              "shown only to the MeeSeva centre operator, and deleted after thirty days. We never keep your full Aadhaar number. Do you agree?",
    },
    "consentNo": {
        "hi": "कोई बात नहीं। आप सीधे मी-सेवा केंद्र जाकर भी आवेदन कर सकते हैं। फ़ोन करने के लिए धन्यवाद।",
        "te": "పరవాలేదు. మీరు నేరుగా మీసేవ కేంద్రానికి వెళ్ళి కూడా దరఖాస్తు చేయవచ్చు. ఫోన్ చేసినందుకు ధన్యవాదాలు.",
        "en": "No problem. You can also apply directly at a MeeSeva centre. Thank you for calling.",
    },
    "firstField": {
        "hi": "धन्यवाद। अब एक-एक सवाल।", "te": "ధన్యవాదాలు. ఇప్పుడు ఒక్కో ప్రశ్న.", "en": "Thank you. Now, one question at a time.",
    },
    "youSaid": {
        "hi": "आपने कहा: {v}। क्या यह सही है?", "te": "మీరు చెప్పింది: {v}. ఇది సరైనదేనా?", "en": "You said: {v}. Is that correct?",
    },
    "askAgain": {"hi": "ठीक है, फिर से बताइए।", "te": "సరే, మళ్ళీ చెప్పండి.", "en": "Okay, please say it again."},
    "notHeard": {
        "hi": "मुझे ठीक से सुनाई नहीं दिया।", "te": "నాకు సరిగ్గా వినిపించలేదు.", "en": "I could not hear that clearly.",
    },
    "sayYesNo": {
        "hi": "कृपया हाँ या ना कहिए, या एक या दो दबाइए।",
        "te": "దయచేసి అవును లేదా కాదు అనండి, లేదా ఒకటి లేదా రెండు నొక్కండి.",
        "en": "Please say yes or no, or press one or two.",
    },
    "goodbyeSilent": {
        "hi": "लगता है आवाज़ नहीं आ रही। आप बाद में फिर से फ़ोन कर सकते हैं, आपका जवाब शुरू से पूछा जाएगा। धन्यवाद।",
        "te": "మీ గొంతు వినిపించడం లేదు. తర్వాత మళ్ళీ ఫోన్ చేయవచ్చు. ధన్యవాదాలు.",
        "en": "I cannot hear you. You can call again later. Thank you.",
    },
    "docs": {
        "hi": "हर जवाब आपने पक्का कर दिया है। मी-सेवा केंद्र पर ये असली कागज़ साथ ले जाइए: {list}।",
        "te": "ప్రతి సమాధానం మీరు ధృవీకరించారు. మీసేవ కేంద్రానికి ఈ అసలు పత్రాలు తీసుకెళ్ళండి: {list}.",
        "en": "You have confirmed every answer. Please take these original papers to the MeeSeva centre: {list}.",
    },
    "done": {
        "hi": "आपका आवेदन तैयार है। आपका आवेदन नंबर है: {id}। फिर से सुनिए: {id}। यह नंबर और कागज़ लेकर नज़दीकी मी-सेवा केंद्र जाइए। "
              "ऑपरेटर यह नंबर डालेंगे, आपका पूरा फ़ॉर्म भरा हुआ मिलेगा, और वे इसे सरकारी पोर्टल पर जमा कर देंगे। कोई फ़ीस किसी एजेंट को मत दीजिए। {sms}धन्यवाद!",
        "te": "మీ దరఖాస్తు సిద్ధంగా ఉంది. మీ దరఖాస్తు నంబర్: {id}. మళ్ళీ వినండి: {id}. ఈ నంబర్, పత్రాలతో దగ్గరలోని మీసేవ కేంద్రానికి వెళ్ళండి. "
              "ఆపరేటర్ ఈ నంబర్ వేస్తే మీ ఫారం పూర్తిగా నిండి కనిపిస్తుంది, వారు దాన్ని ప్రభుత్వ పోర్టల్‌లో సమర్పిస్తారు. ఏ ఏజెంట్‌కూ డబ్బు ఇవ్వకండి. {sms}ధన్యవాదాలు!",
        "en": "Your application is ready. Your application number is: {id}. Once more: {id}. Take this number and your papers to the nearest MeeSeva centre. "
              "The operator enters the number, sees your form already filled, and submits it on the government portal. Do not pay any agent. {sms}Thank you!",
    },
    "smsSent": {
        "hi": "यह नंबर आपको SMS से भी भेज दिया गया है। ", "te": "ఈ నంబర్ మీకు SMS ద్వారా కూడా పంపాము. ", "en": "We have also sent this number to you by SMS. ",
    },
    "sms": {
        "hi": "सरकारी साथी: आपका {scheme} आवेदन तैयार है। नंबर {id}. यह नंबर और कागज़ लेकर मी-सेवा केंद्र जाएँ। किसी एजेंट को पैसे न दें।",
        "te": "సర్కారీ సాథీ: మీ {scheme} దరఖాస్తు సిద్ధం. నంబర్ {id}. ఈ నంబర్, పత్రాలతో మీసేవ కేంద్రానికి వెళ్ళండి. ఏజెంట్‌కు డబ్బు ఇవ్వకండి.",
        "en": "Sarkari Saathi: your {scheme} application is ready. Number {id}. Take it and your papers to a MeeSeva centre. Do not pay any agent.",
    },
    "error": {
        "hi": "माफ़ कीजिए, कुछ गड़बड़ हुई। कृपया थोड़ी देर बाद फिर फ़ोन कीजिए।",
        "te": "క్షమించండి, ఏదో సమస్య వచ్చింది. దయచేసి కొంత సేపటి తర్వాత మళ్ళీ ఫోన్ చేయండి.",
        "en": "Sorry, something went wrong. Please call again a little later.",
    },
    # Status check: a blind or non-reading person follows up by phone with the token number.
    "statusAsk": {
        "hi": "अपना टोकन नंबर बताइए। एस एस के बाद के आठ अंक।",
        "te": "మీ టోకెన్ నంబర్ చెప్పండి. ఎస్ ఎస్ తర్వాత ఉండే ఎనిమిది అంకెలు.",
        "en": "Please tell me your token number: the eight digits after S S.",
    },
    "statusNotFound": {
        "hi": "माफ़ कीजिए, यह टोकन नंबर नहीं मिला। फिर से बताइए।",
        "te": "క్షమించండి, ఈ టోకెన్ నంబర్ దొరకలేదు. మళ్ళీ చెప్పండి.",
        "en": "Sorry, I could not find that token number. Please say it again.",
    },
    "statusGiveUp": {
        "hi": "माफ़ कीजिए, आवेदन नहीं मिला। कृपया दफ़्तर के काउंटर पर पूछिए। धन्यवाद।",
        "te": "క్షమించండి, దరఖాస్తు దొరకలేదు. దయచేసి ఆఫీసు కౌంటర్‌లో అడగండి. ధన్యవాదాలు.",
        "en": "Sorry, I could not find the application. Please ask at the office counter. Thank you.",
    },
    "status_prepared": {
        "hi": "{name}जी, आपका {scheme} का आवेदन, टोकन {id}, दफ़्तर की डेस्क पर तैयार है। अपने असली कागज़ लेकर काउंटर पर जाइए। धन्यवाद।",
        "te": "{name} గారూ, మీ {scheme} దరఖాస్తు, టోకెన్ {id}, ఆఫీసు డెస్క్ దగ్గర సిద్ధంగా ఉంది. మీ అసలు పత్రాలతో కౌంటర్‌కు వెళ్ళండి. ధన్యవాదాలు.",
        "en": "{name}, your {scheme} application, token {id}, is ready at the office desk. Please go to the counter with your original papers. Thank you.",
    },
    "status_submitted": {
        "hi": "{name}जी, आपका {scheme} का आवेदन, टोकन {id}, अधिकारी ने सरकारी पोर्टल पर जमा कर दिया है। अब विभाग जाँच करेगा। धन्यवाद।",
        "te": "{name} గారూ, మీ {scheme} దరఖాస్తు, టోకెన్ {id}, అధికారి ప్రభుత్వ పోర్టల్‌లో సమర్పించారు. ఇప్పుడు శాఖ పరిశీలిస్తుంది. ధన్యవాదాలు.",
        "en": "{name}, your {scheme} application, token {id}, has been filed on the government portal by the officer. The department will now check it. Thank you.",
    },
    "status_verification": {
        "hi": "{name}जी, आपका {scheme} का आवेदन, टोकन {id}, विभाग में जाँच में है। जाँच पूरी होने पर बताया जाएगा। धन्यवाद।",
        "te": "{name} గారూ, మీ {scheme} దరఖాస్తు, టోకెన్ {id}, శాఖలో పరిశీలనలో ఉంది. పూర్తయ్యాక తెలియజేస్తారు. ధన్యవాదాలు.",
        "en": "{name}, your {scheme} application, token {id}, is being verified by the department. You will be told when it is done. Thank you.",
    },
    "status_approved": {
        "hi": "बधाई हो {name}जी! आपका {scheme} का आवेदन, टोकन {id}, मंज़ूर हो गया है। धन्यवाद।",
        "te": "అభినందనలు {name} గారూ! మీ {scheme} దరఖాస్తు, టోకెన్ {id}, ఆమోదించబడింది. ధన్యవాదాలు.",
        "en": "Congratulations {name}! Your {scheme} application, token {id}, has been approved. Thank you.",
    },
    "status_rejected": {
        "hi": "{name}जी, आपका {scheme} का आवेदन, टोकन {id}, वापस भेजा गया है। कारण: {reason}। कृपया दफ़्तर आइए। धन्यवाद।",
        "te": "{name} గారూ, మీ {scheme} దరఖాస్తు, టోకెన్ {id}, వెనక్కి పంపబడింది. కారణం: {reason}. దయచేసి ఆఫీసుకు రండి. ధన్యవాదాలు.",
        "en": "{name}, your {scheme} application, token {id}, was sent back. Reason: {reason}. Please visit the office. Thank you.",
    },
    # Office and visit time, said at the end of every application.
    "visit": {
        "hi": "आपका केंद्र है: {office}। आइए {when}। लाइन में खड़े होने की ज़रूरत नहीं।",
        "te": "మీ కేంద్రం: {office}. రండి: {when}. క్యూలో నిలబడాల్సిన అవసరం లేదు.",
        "en": "Your centre is {office}. Please come {when}. No need to stand in the queue.",
    },
    "visitKiosk": {
        "hi": "काउंटर पर आपकी बारी: {when}।",
        "te": "కౌంటర్ వద్ద మీ వంతు: {when}.",
        "en": "Your turn at the counter: {when}.",
    },
    # Ration pickup: queue number and time, instead of standing in line for hours.
    "rationDone": {
        "hi": "हो गया! आपका राशन टोकन बन गया। कतार में आपका नंबर है {q}। {shop} पर आइए {when}। तब तक घर पर रहिए, लाइन में खड़े होने की ज़रूरत नहीं। "
              "अपना राशन कार्ड साथ लाइए। आपका टोकन नंबर है {id}। धन्यवाद!",
        "te": "అయిపోయింది! మీ రేషన్ టోకెన్ సిద్ధం. క్యూలో మీ నంబర్ {q}. {shop}కి రండి: {when}. అప్పటి వరకు ఇంట్లోనే ఉండండి, లైన్‌లో నిలబడాల్సిన అవసరం లేదు. "
              "మీ రేషన్ కార్డు తీసుకురండి. మీ టోకెన్ నంబర్ {id}. ధన్యవాదాలు!",
        "en": "Done! Your ration token is ready. Your number in the queue is {q}. Please come to {shop} {when}. "
              "Stay home until then, no need to stand in the line. Bring your ration card. Your token number is {id}. Thank you!",
    },
    "rationSms": {
        "hi": "सरकारी साथी: राशन टोकन {id}. कतार नंबर {q}. {shop}, {when}. राशन कार्ड साथ लाएँ।",
        "te": "సర్కారీ సాథీ: రేషన్ టోకెన్ {id}. క్యూ నంబర్ {q}. {shop}, {when}. రేషన్ కార్డు తీసుకురండి.",
        "en": "Sarkari Saathi: ration token {id}. Queue number {q}. {shop}, {when}. Bring your ration card.",
    },
    "rationStatus": {
        "hi": "आपका राशन टोकन तैयार है। कतार में आपका नंबर {q} है। {shop} पर आइए {when}। धन्यवाद।",
        "te": "మీ రేషన్ టోకెన్ సిద్ధంగా ఉంది. క్యూలో మీ నంబర్ {q}. {shop}కి రండి: {when}. ధన్యవాదాలు.",
        "en": "Your ration token is ready. Your number in the queue is {q}. Please come to {shop} {when}. Thank you.",
    },
    # Pensions: new registration gets the eligibility check; an existing pensioner goes straight to the details.
    "isNew": {
        "hi": "क्या यह नया पंजीकरण है? पहली बार आवेदन कर रहे हैं तो हाँ कहिए। अगर पहले से पेंशन मिलती है, तो ना कहिए।",
        "te": "ఇది కొత్త నమోదా? మొదటిసారి దరఖాస్తు చేస్తుంటే అవును అనండి. ఇప్పటికే పింఛను వస్తుంటే కాదు అనండి.",
        "en": "Is this a new registration? Say yes if you are applying for the first time. Say no if you already get this pension.",
    },
    "consentExisting": {
        "hi": "ठीक है, आप पहले से पंजीकृत हैं। अब मैं आपका विवरण पूछूँगी: नाम, आधार और बैंक की जानकारी। यह सिर्फ़ दफ़्तर को दिखेगी, "
              "और आधार का पूरा नंबर हम नहीं रखते। क्या आप तैयार हैं?",
        "te": "సరే, మీరు ఇప్పటికే నమోదై ఉన్నారు. ఇప్పుడు మీ వివరాలు అడుగుతాను: పేరు, ఆధార్, బ్యాంక్ వివరాలు. ఇవి ఆఫీసుకు మాత్రమే కనిపిస్తాయి, "
              "పూర్తి ఆధార్ నంబర్ మేము దాచుకోము. సిద్ధమా?",
        "en": "Okay, you are already registered. Now I will ask your details: name, Aadhaar and bank details. Only the office sees them, "
              "and we never keep your full Aadhaar number. Shall we start?",
    },
    # The officer's slots for today are all taken.
    "rationFull": {
        "hi": "माफ़ कीजिए, {shop} पर आज के सभी समय ({window}) भर चुके हैं। कृपया कुछ समय बाद आइए या फिर से कॉल कीजिए। आपका आवेदन सहेज लिया गया है, टोकन नंबर {id}।",
        "te": "క్షమించండి, {shop}లో ఈరోజు సమయాలన్నీ ({window}) నిండిపోయాయి. దయచేసి కొంత సమయం తర్వాత రండి లేదా మళ్ళీ కాల్ చేయండి. మీ దరఖాస్తు సేవ్ అయింది, టోకెన్ నంబర్ {id}.",
        "en": "Sorry, all of today's slots at {shop} ({window}) are full. Please come after some time, or call again later. Your application is saved, token number {id}.",
    },
}

# Same meaning as the web app's error messages, worded for the phone.
ERRORS = {
    "empty": {"hi": "मुझे जवाब नहीं मिला।", "te": "నాకు సమాధానం అందలేదు.", "en": "I did not catch an answer."},
    "bad_name": {"hi": "नाम में अंक नहीं होने चाहिए। फिर से बताइए।", "te": "పేరులో అంకెలు ఉండకూడదు. మళ్ళీ చెప్పండి.", "en": "A name should not have numbers. Please say it again."},
    "bad_age": {"hi": "उम्र अठारह से एक सौ बीस के बीच बताइए।", "te": "వయస్సు పద్దెనిమిది నుండి నూట ఇరవై మధ్య చెప్పండి.", "en": "Please say an age between eighteen and one hundred and twenty."},
    "below_min_age": {
        "hi": "इस पेंशन के लिए उम्र कम है। अगर गलत सुनाई दिया हो तो दोबारा बताइए।",
        "te": "ఈ పింఛనుకు వయస్సు తక్కువ. తప్పుగా వినిపిస్తే మళ్ళీ చెప్పండి.",
        "en": "That age is below the limit for this pension. If I heard it wrong, please say it again.",
    },
    "bad_phone": {"hi": "मोबाइल नंबर दस अंकों का होता है। फिर से बताइए।", "te": "మొబైల్ నంబర్ పది అంకెలు. మళ్ళీ చెప్పండి.", "en": "A mobile number has ten digits. Please say it again."},
    "bad_aadhaar": {"hi": "आधार नंबर बारह अंकों का होता है। चार-चार अंक रुककर बोलिए।", "te": "ఆధార్ నంబర్ పన్నెండు అంకెలు. నాలుగు నాలుగుగా చెప్పండి.", "en": "An Aadhaar number has twelve digits. Say four at a time."},
    "bad_aadhaar_start": {
        "hi": "आधार नंबर कभी शून्य या एक से शुरू नहीं होता। कार्ड देखकर फिर से बोलिए।",
        "te": "ఆధార్ నంబర్ సున్నా లేదా ఒకటితో మొదలవదు. కార్డు చూసి మళ్ళీ చెప్పండి.",
        "en": "An Aadhaar number never starts with zero or one. Please read it from the card again.",
    },
    "bad_aadhaar_check": {
        "hi": "यह आधार नंबर सही नहीं लगता, शायद एक अंक गलत सुनाई दिया। कार्ड देखकर फिर से बोलिए, या बटन से दबाइए।",
        "te": "ఈ ఆధార్ నంబర్ సరిగ్గా లేదు, ఒక అంకె తప్పుగా వినిపించి ఉండవచ్చు. కార్డు చూసి మళ్ళీ చెప్పండి, లేదా బటన్లతో నొక్కండి.",
        "en": "That Aadhaar number does not look valid; one digit may have been misheard. Read it from the card again, or type it on the keypad.",
    },
    "bad_id": {"hi": "आईडी नंबर समझ नहीं आया। एक-एक अंक बोलिए, या बटन से दबाइए।", "te": "ఐడీ నంబర్ అర్థం కాలేదు. ఒక్కో అంకె చెప్పండి, లేదా బటన్లతో నొక్కండి.", "en": "I could not get the ID number. Say it one digit at a time, or type it."},
    "bad_shop": {"hi": "दुकान नंबर समझ नहीं आया। राशन कार्ड पर लिखा दुकान नंबर एक-एक अंक बोलिए।", "te": "షాపు నంబర్ అర్థం కాలేదు. రేషన్ కార్డుపై ఉన్న షాపు నంబర్ ఒక్కో అంకె చెప్పండి.", "en": "I could not get the shop number. Please say the shop number on your ration card, one digit at a time."},
    "bad_card": {"hi": "राशन कार्ड नंबर पूरा नहीं आया। कार्ड देखकर एक-एक अंक बोलिए, या बटन से दबाइए।", "te": "రేషన్ కార్డు నంబర్ పూర్తిగా రాలేదు. కార్డు చూసి ఒక్కో అంకె చెప్పండి, లేదా బటన్లతో నొక్కండి.", "en": "I did not get the full ration card number. Read it from the card one digit at a time, or type it."},
    "bad_account": {"hi": "खाता नंबर नौ से अठारह अंकों का होता है। पासबुक देखकर बोलिए।", "te": "ఖాతా నంబర్ తొమ్మిది నుండి పద్దెనిమిది అంకెలు. పాస్‌బుక్ చూసి చెప్పండి.", "en": "An account number has nine to eighteen digits. Read it from your passbook."},
    "bad_ifsc": {"hi": "IFSC कोड में ग्यारह अक्षर होते हैं। एक-एक अक्षर बोलिए।", "te": "IFSC కోడ్‌లో పదకొండు అక్షరాలు ఉంటాయి. ఒక్కో అక్షరం చెప్పండి.", "en": "An IFSC code has eleven characters. Say them one at a time."},
    "bad_date": {"hi": "तारीख, महीना और साल बताइए।", "te": "తేదీ, నెల, సంవత్సరం చెప్పండి.", "en": "Please say the day, month and year."},
}

MONTHS = {
    "hi": ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"],
    "te": ["జనవరి", "ఫిబ్రవరి", "మార్చి", "ఏప్రిల్", "మే", "జూన్", "జూలై", "ఆగస్టు", "సెప్టెంబర్", "అక్టోబర్", "నవంబర్", "డిసెంబర్"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
}


def t(key: str, lang: str, **kw) -> str:
    s = T[key].get(lang) or T[key]["en"]
    return s.format(**kw) if kw else s


def spoken(ftype: str, value: str | None, lang: str) -> str:
    """How a value is read back on the call: digits in small groups, dates in words."""
    if not value:
        return ""
    v = str(value)

    def groups(s: str, n: int) -> str:
        return ", ".join(" ".join(s[i:i + n]) for i in range(0, len(s), n))

    if ftype == "aadhaar":
        return groups(v, 4)
    if ftype == "phone":
        return groups(v, 5)
    if ftype == "account":
        return groups(v, 3)
    if ftype in ("card", "shop", "id"):
        return groups(v, 4)
    if ftype == "ifsc":
        return " ".join(v)
    if ftype == "date":
        y, m, d = (int(x) for x in v.split("-"))
        return f"{d} {MONTHS[lang][m - 1]} {y}"
    return v


def spoken_id(app_id: str) -> str:
    """'SS-4821-0937' -> 'S S, 4 8 2 1, 0 9 3 7'."""
    return ", ".join(" ".join(part) for part in app_id.split("-"))
