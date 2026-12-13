"""Scheme catalogue: eligibility questions, form fields and documents per scheme.

Every prompt exists in Hindi (hi), Telugu (te) and English (en).
Two schemes work end to end (widow pension, old-age pension); the scheme
finder recognises three more and says they are coming soon. Adding a scheme
is configuration: pick its questions, fields and documents below.
"""

LANGS = ("hi", "te", "en")

SCHEMES = {
    "widow_pension": {
        "name": {"hi": "विधवा पेंशन", "te": "వితంతు పింఛను", "en": "Widow Pension"},
        "available": True,
        "keywords": [
            "vidhwa", "vidhva", "widow", "pati nahi", "pati ki maut", "pati guzar",
            "pati gujar", "pati ka dehant", "husband died", "husband passed",
            "विधवा", "पति नहीं", "पति की मृत्यु", "पति गुजर", "पति का देहांत", "पति नही",
            "వితంతు", "భర్త చనిపోయ", "భర్త లేరు", "భర్త మరణ",
        ],
    },
    "old_age_pension": {
        "name": {"hi": "वृद्धावस्था पेंशन", "te": "వృద్ధాప్య పింఛను", "en": "Old-age Pension"},
        "available": True,
        "keywords": ["budhapa", "budhape", "old age", "vridha", "vriddha", "buzurg", "senior citizen", "बुढ़ापा", "बुढ़ापे",
                     "वृद्धा", "बुजुर्ग", "बूढ़", "వృద్ధాప్య", "ముసలి", "వయసు పింఛను", "వృద్ధుల"],
    },
    "disability_pension": {
        "name": {"hi": "दिव्यांग पेंशन", "te": "దివ్యాంగుల పింఛను", "en": "Disability Pension"},
        "available": True,
        "keywords": ["disability", "disabled", "handicap", "divyang", "viklang", "blind", "andha", "andhi", "netraheen",
                     "deaf", "behra", "cannot see", "can't see", "cannot walk", "दिव्यांग", "विकलांग", "अंधा", "अंधी",
                     "नेत्रहीन", "दिखाई नहीं", "देख नहीं", "बहरा", "बहरी", "सुनाई नहीं", "चल नहीं", "దివ్యాంగ", "వికలాంగ", "అంధ",
                     "కళ్ళు కనిపించ", "చూపు లేదు", "కనిపించదు", "చెవిటి", "వినిపించదు", "నడవలే", "సదరం"],
    },
    "ration_card": {
        "name": {"hi": "राशन आवेदन", "te": "రేషన్ దరఖాస్తు", "en": "Ration application"},
        "available": True,
        "keywords": ["ration", "rashan", "raashan", "ration shop", "fair price", "rice", "chawal", "biyyam", "kota",
                     "राशन", "राशन की दुकान", "कोटा", "चावल", "गेहूं", "रेशन",
                     "రేషన్", "రేషను", "రేషన్ షాపు", "బియ్యం", "కోటా", "రేషన్ కార్డ్", "రేషన్ కార్డు"],
    },
    "pm_kisan": {
        "name": {"hi": "पीएम किसान", "te": "పీఎం కిసాన్", "en": "PM-Kisan"},
        "available": False,
        "keywords": ["kisan", "farmer", "kheti", "किसान", "खेती", "రైతు", "కిసాన్"],
    },
    "ayushman": {
        "name": {"hi": "आयुष्मान भारत", "te": "ఆయుష్మాన్ భారత్", "en": "Ayushman Bharat"},
        "available": False,
        "keywords": ["ayushman", "health card", "ilaj", "hospital", "आयुष्मान", "इलाज", "ఆయుష్మాన్", "ఆసుపత్రి"],
    },
}

# Generic "pension" with no other signal -> ask about widow pension (our supported flow).
PENSION_WORDS = ["pension", "pension", "पेंशन", "पेन्शन", "పింఛను", "పెన్షన్", "పింఛన్"]

WIDOW_ELIGIBILITY = [
    {
        "id": "age_18",
        "q": {
            "hi": "क्या आपकी उम्र अठारह साल से ज़्यादा है?",
            "te": "మీ వయస్సు పద్దెనిమిది సంవత్సరాల కంటే ఎక్కువా?",
            "en": "Are you older than eighteen years?",
        },
        "fail": {
            "hi": "इस पेंशन के लिए उम्र अठारह साल से ज़्यादा होनी चाहिए।",
            "te": "ఈ పింఛనుకు వయస్సు పద్దెనిమిది సంవత్సరాలు దాటి ఉండాలి.",
            "en": "This pension needs you to be older than eighteen.",
        },
    },
    {
        "id": "husband_deceased",
        "q": {
            "hi": "क्या आपके पति का देहांत हो चुका है?",
            "te": "మీ భర్త మరణించారా?",
            "en": "Has your husband passed away?",
        },
        "fail": {
            "hi": "यह पेंशन उन महिलाओं के लिए है जिनके पति का देहांत हो चुका है।",
            "te": "ఈ పింఛను భర్తను కోల్పోయిన మహిళలకు మాత్రమే.",
            "en": "This pension is only for women whose husband has passed away.",
        },
    },
    {
        "id": "low_income",
        "q": {
            "hi": "क्या आपके परिवार की सालाना आमदनी दो लाख रुपये से कम है?",
            "te": "మీ కుటుంబ సంవత్సర ఆదాయం రెండు లక్షల రూపాయల కంటే తక్కువా?",
            "en": "Is your family's yearly income less than two lakh rupees?",
        },
        "fail": {
            "hi": "इस पेंशन के लिए परिवार की आमदनी कम होनी चाहिए।",
            "te": "ఈ పింఛనుకు కుటుంబ ఆదాయం తక్కువగా ఉండాలి.",
            "en": "This pension is for families with a low income.",
        },
    },
]

OLD_AGE_ELIGIBILITY = [
    {
        "id": "age_60",
        "q": {
            "hi": "क्या आपकी उम्र साठ साल या उससे ज़्यादा है?",
            "te": "మీ వయస్సు అరవై సంవత్సరాలు లేదా అంతకంటే ఎక్కువా?",
            "en": "Are you sixty years old or more?",
        },
        "fail": {
            "hi": "वृद्धावस्था पेंशन साठ साल की उम्र से मिलती है।",
            "te": "వృద్ధాప్య పింఛను అరవై సంవత్సరాల వయస్సు నుండి వస్తుంది.",
            "en": "The old-age pension starts at sixty years of age.",
        },
    },
    {
        "id": "no_govt_pension",
        "q": {
            "hi": "क्या आपको अभी कोई दूसरी सरकारी पेंशन नहीं मिल रही है?",
            "te": "మీకు ప్రస్తుతం వేరే ప్రభుత్వ పింఛను రావడం లేదు కదా?",
            "en": "Are you currently not getting any other government pension?",
        },
        "fail": {
            "hi": "जिन्हें पहले से सरकारी पेंशन मिल रही है, उन्हें यह पेंशन नहीं मिलती।",
            "te": "ఇప్పటికే ప్రభుత్వ పింఛను పొందుతున్నవారికి ఇది రాదు.",
            "en": "People already getting a government pension cannot get this one.",
        },
    },
    WIDOW_ELIGIBILITY[2],  # low family income
]

DISABILITY_ELIGIBILITY = [
    {
        "id": "disability_certificate",
        "q": {
            "hi": "क्या आपके पास सरकारी दिव्यांग प्रमाण पत्र है, जिसमें चालीस प्रतिशत या उससे ज़्यादा दिव्यांगता लिखी है? तेलंगाना में इसे सदरम प्रमाण पत्र कहते हैं।",
            "te": "మీ దగ్గర నలభై శాతం లేదా అంతకంటే ఎక్కువ వైకల్యం ఉన్నట్లు ప్రభుత్వ దివ్యాంగుల ధృవీకరణ పత్రం ఉందా? తెలంగాణలో దీన్ని సదరం సర్టిఫికెట్ అంటారు.",
            "en": "Do you have a government disability certificate showing forty percent or more disability? In Telangana it is called the SADAREM certificate.",
        },
        "fail": {
            "hi": "इस पेंशन के लिए पहले दिव्यांग प्रमाण पत्र बनवाना होता है। इसके लिए सरकारी अस्पताल के सदरम शिविर में जाँच होती है।",
            "te": "ఈ పింఛనుకు ముందు దివ్యాంగుల ధృవీకరణ పత్రం కావాలి. దాని కోసం ప్రభుత్వ ఆసుపత్రిలో సదరం శిబిరంలో పరీక్ష చేస్తారు.",
            "en": "This pension first needs a disability certificate. It is issued after an assessment at a government hospital's SADAREM camp.",
        },
    },
    OLD_AGE_ELIGIBILITY[1],  # no other government pension
    WIDOW_ELIGIBILITY[2],  # low family income
]

# type: text | name | date | age | phone | aadhaar | account | ifsc
FIELDS = [
    # ---- Ration pickup: four questions, then a queue number and a time to come
    {
        "id": "ration_shop", "type": "shop", "icon": "🏪",
        "label": {"hi": "राशन दुकान नंबर", "te": "రేషన్ షాపు నంబర్", "en": "Ration shop number"},
        "q": {"hi": "आपकी राशन दुकान का नंबर क्या है?", "te": "మీ రేషన్ షాపు నంబర్ ఎంత?", "en": "What is your ration shop number?"},
        "example": {"hi": "राशन कार्ड पर लिखा दुकान नंबर, जैसे: 2104", "te": "రేషన్ కార్డుపై ఉన్న షాపు నంబర్, ఉదా: 2104",
                    "en": "The shop number on your ration card, for example: 2104"},
    },
    {
        "id": "ration_card_no", "type": "card", "icon": "🎫",
        "label": {"hi": "राशन कार्ड नंबर", "te": "రేషన్ కార్డు నంబర్", "en": "Ration card number"},
        "q": {"hi": "आपका राशन कार्ड नंबर बताइए।", "te": "మీ రేషన్ కార్డు నంబర్ చెప్పండి.", "en": "Please tell me your ration card number."},
        "example": {"hi": "कार्ड पर लिखा नंबर, एक-एक अंक बोलिए", "te": "కార్డుపై ఉన్న నంబర్, ఒక్కో అంకె చెప్పండి",
                    "en": "The number on the card, one digit at a time"},
    },
    {
        "id": "head_name", "type": "name", "icon": "👨‍👩‍👧",
        "label": {"hi": "परिवार के मुखिया का नाम", "te": "కుటుంబ పెద్ద పేరు", "en": "Head of family"},
        "q": {"hi": "राशन कार्ड पर परिवार के मुखिया का नाम क्या है?", "te": "రేషన్ కార్డులో కుటుంబ పెద్ద పేరు ఏమిటి?",
              "en": "What is the name of the head of the family on the ration card?"},
        "example": {"hi": "जैसे: रामय्या", "te": "ఉదా: రామయ్య", "en": "For example: Ramaiah"},
    },
    {
        "id": "visitor_name", "type": "name", "icon": "🚶",
        "label": {"hi": "राशन लेने कौन आएगा", "te": "రేషన్ తీసుకోవడానికి ఎవరు వస్తారు", "en": "Person collecting"},
        "q": {"hi": "राशन लेने कौन आएगा? उनका नाम बताइए।", "te": "రేషన్ తీసుకోవడానికి ఎవరు వస్తారు? వారి పేరు చెప్పండి.",
              "en": "Who will come to collect the ration? Please tell me their name."},
        "example": {"hi": "कार्ड में लिखे परिवार का कोई भी सदस्य", "te": "కార్డులో ఉన్న కుటుంబ సభ్యులెవరైనా",
                    "en": "Any family member listed on the card"},
    },
    {
        "id": "full_name", "type": "name", "icon": "👩",
        "label": {"hi": "आपका नाम", "te": "మీ పేరు", "en": "Your name"},
        "q": {"hi": "आपका पूरा नाम क्या है?", "te": "మీ పూర్తి పేరు ఏమిటి?", "en": "What is your full name?"},
        "example": {"hi": "जैसे: कमला देवी", "te": "ఉదా: లక్ష్మి దేవి", "en": "For example: Kamla Devi"},
    },
    {
        "id": "husband_name", "type": "name", "icon": "👤",
        "label": {"hi": "पति का नाम", "te": "భర్త పేరు", "en": "Husband's name"},
        "q": {"hi": "आपके पति का नाम क्या था?", "te": "మీ భర్త పేరు ఏమిటి?", "en": "What was your husband's name?"},
        "example": {"hi": "जैसे: रमेश कुमार", "te": "ఉదా: రమేష్ రెడ్డి", "en": "For example: Ramesh Kumar"},
    },
    {
        "id": "guardian_name", "type": "name", "icon": "👤",
        "label": {"hi": "पिता या पति का नाम", "te": "తండ్రి లేదా భర్త పేరు", "en": "Father's or husband's name"},
        "q": {"hi": "आपके पिता या पति का नाम क्या है?", "te": "మీ తండ్రి లేదా భర్త పేరు ఏమిటి?", "en": "What is your father's or husband's name?"},
        "example": {"hi": "जैसे: रामलाल", "te": "ఉదా: వెంకటేశ్వర్లు", "en": "For example: Ram Lal"},
    },
    {
        "id": "death_date", "type": "date", "icon": "📅",
        "label": {"hi": "पति के देहांत की तारीख", "te": "భర్త మరణించిన తేదీ", "en": "Date husband passed away"},
        "q": {
            "hi": "आपके पति का देहांत किस तारीख को हुआ था?",
            "te": "మీ భర్త ఏ తేదీన మరణించారు?",
            "en": "On what date did your husband pass away?",
        },
        "example": {"hi": "जैसे: पंद्रह मार्च दो हज़ार चौबीस", "te": "ఉదా: 15 మార్చి 2024", "en": "For example: 15 March 2024"},
    },
    {
        "id": "disability_type", "type": "text", "icon": "♿",
        "label": {"hi": "दिव्यांगता", "te": "వైకల్యం రకం", "en": "Type of disability"},
        "q": {"hi": "आपको किस तरह की दिव्यांगता है? जैसे, दिखाई नहीं देता, सुनाई नहीं देता, या चल नहीं पाते।",
              "te": "మీకు ఏ రకమైన వైకల్యం ఉంది? ఉదాహరణకు, కళ్ళు కనిపించవు, వినిపించదు, లేదా నడవలేరు.",
              "en": "What kind of disability do you have? For example, cannot see, cannot hear, or cannot walk."},
        "example": {"hi": "जैसे: दिखाई नहीं देता", "te": "ఉదా: కళ్ళు కనిపించవు", "en": "For example: cannot see"},
    },
    {
        "id": "age", "type": "age", "icon": "🎂",
        "label": {"hi": "उम्र", "te": "వయస్సు", "en": "Age"},
        "q": {"hi": "आपकी उम्र कितनी है?", "te": "మీ వయస్సు ఎంత?", "en": "How old are you?"},
        "example": {"hi": "जैसे: पचपन साल", "te": "ఉదా: 55 సంవత్సరాలు", "en": "For example: 55 years"},
    },
    {
        "id": "village", "type": "text", "icon": "🏡",
        "label": {"hi": "गाँव / शहर", "te": "గ్రామం / పట్టణం", "en": "Village / town"},
        "q": {"hi": "आप किस गाँव या शहर में रहती हैं?", "te": "మీరు ఏ గ్రామం లేదా పట్టణంలో ఉంటారు?", "en": "Which village or town do you live in?"},
        "example": {"hi": "जैसे: रामपुर", "te": "ఉదా: కొండాపూర్", "en": "For example: Rampur"},
    },
    {
        "id": "district", "type": "text", "icon": "🗺️",
        "label": {"hi": "ज़िला", "te": "జిల్లా", "en": "District"},
        "q": {"hi": "आपका ज़िला कौन सा है?", "te": "మీ జిల్లా ఏది?", "en": "Which district?"},
        "example": {"hi": "जैसे: गया", "te": "ఉదా: నల్గొండ", "en": "For example: Gaya"},
    },
    {
        "id": "mobile", "type": "phone", "icon": "📱",
        "label": {"hi": "मोबाइल नंबर", "te": "మొబైల్ నంబర్", "en": "Mobile number"},
        "q": {"hi": "आपका मोबाइल नंबर बताइए।", "te": "మీ మొబైల్ నంబర్ చెప్పండి.", "en": "Please tell me your mobile number."},
        "example": {"hi": "दस अंकों का नंबर", "te": "పది అంకెల నంబర్", "en": "A ten-digit number"},
    },
    {
        "id": "aadhaar", "type": "aadhaar", "icon": "🪪",
        "label": {"hi": "आधार नंबर", "te": "ఆధార్ నంబర్", "en": "Aadhaar number"},
        "q": {
            "hi": "अपना बारह अंकों का आधार नंबर बताइए।",
            "te": "మీ పన్నెండు అంకెల ఆధార్ నంబర్ చెప్పండి.",
            "en": "Please tell me your twelve-digit Aadhaar number.",
        },
        "example": {"hi": "चार-चार अंक रुककर बोलें", "te": "నాలుగు నాలుగు అంకెలుగా చెప్పండి", "en": "Say it four digits at a time"},
    },
    {
        "id": "bank_account", "type": "account", "icon": "🏦",
        "label": {"hi": "बैंक खाता नंबर", "te": "బ్యాంక్ ఖాతా నంబర్", "en": "Bank account number"},
        "q": {"hi": "आपका बैंक खाता नंबर क्या है?", "te": "మీ బ్యాంక్ ఖాతా నంబర్ ఏమిటి?", "en": "What is your bank account number?"},
        "example": {"hi": "पासबुक के पहले पन्ने पर लिखा होता है", "te": "పాస్‌బుక్ మొదటి పేజీలో ఉంటుంది", "en": "It is on the first page of your passbook"},
    },
    {
        "id": "ifsc", "type": "ifsc", "icon": "🔤",
        "label": {"hi": "बैंक IFSC कोड", "te": "బ్యాంక్ IFSC కోడ్", "en": "Bank IFSC code"},
        "q": {
            "hi": "बैंक का IFSC कोड बताइए। यह भी पासबुक पर लिखा होता है।",
            "te": "బ్యాంక్ IFSC కోడ్ చెప్పండి. ఇది కూడా పాస్‌బుక్‌లో ఉంటుంది.",
            "en": "Please tell me the bank IFSC code. It is also printed in your passbook.",
        },
        "example": {"hi": "जैसे: एस बी आई एन ज़ीरो ज़ीरो ज़ीरो एक दो तीन चार", "te": "ఉదా: SBIN0001234", "en": "For example: S B I N zero zero zero one two three four"},
    },
]

DOCUMENTS = [
    {"id": "ration_card_doc", "icon": "🎫", "label": {"hi": "राशन कार्ड", "te": "రేషన్ కార్డు", "en": "Ration card"}},
    {"id": "aadhaar_card", "icon": "🪪", "label": {"hi": "आधार कार्ड", "te": "ఆధార్ కార్డు", "en": "Aadhaar card"}},
    {"id": "death_certificate", "icon": "📄", "label": {"hi": "पति का मृत्यु प्रमाण पत्र", "te": "భర్త మరణ ధృవీకరణ పత్రం", "en": "Husband's death certificate"}},
    {"id": "age_proof", "icon": "🎂", "label": {"hi": "उम्र का प्रमाण (वोटर कार्ड या जन्म प्रमाण पत्र)", "te": "వయస్సు రుజువు (ఓటర్ కార్డు లేదా జనన ధృవీకరణ)", "en": "Age proof (voter card or birth certificate)"}},
    {"id": "disability_certificate", "icon": "♿", "label": {"hi": "दिव्यांग प्रमाण पत्र (सदरम)", "te": "దివ్యాంగుల ధృవీకరణ పత్రం (సదరం)", "en": "Disability certificate (SADAREM)"}},
    {"id": "passbook", "icon": "🏦", "label": {"hi": "बैंक पासबुक का पहला पन्ना", "te": "బ్యాంక్ పాస్‌బుక్ మొదటి పేజీ", "en": "First page of bank passbook"}},
]


# "What does that mean?" — a plain explanation for every question, read before asking again.
FIELD_HELP = {
    "ration_shop": {
        "hi": "राशन दुकान का नंबर आपके राशन कार्ड पर लिखा होता है, या दुकान के बोर्ड पर। सिर्फ़ अंक बोलिए या बटन से दबाइए।",
        "te": "రేషన్ షాపు నంబర్ మీ రేషన్ కార్డుపై లేదా షాపు బోర్డుపై ఉంటుంది. అంకెలు మాత్రమే చెప్పండి, లేదా బటన్లతో నొక్కండి.",
        "en": "The ration shop number is printed on your ration card or on the shop's board. Just say the digits, or type them.",
    },
    "ration_card_no": {
        "hi": "राशन कार्ड के ऊपर लिखा लंबा नंबर। अक्षर छोड़ दीजिए, सिर्फ़ अंक बोलिए।",
        "te": "రేషన్ కార్డు పైభాగంలో ఉన్న పొడవైన నంబర్. అక్షరాలు వదిలేసి, అంకెలు మాత్రమే చెప్పండి.",
        "en": "The long number at the top of the ration card. Skip any letters, just say the digits.",
    },
    "head_name": {
        "hi": "राशन कार्ड पर सबसे पहले जिसका नाम लिखा है, वही परिवार का मुखिया है।",
        "te": "రేషన్ కార్డులో మొదట ఎవరి పేరు ఉందో వారే కుటుంబ పెద్ద.",
        "en": "The first name printed on the ration card is the head of the family.",
    },
    "visitor_name": {
        "hi": "कार्ड में लिखा परिवार का कोई भी सदस्य आ सकता है। दुकान पर उनका अंगूठा लगेगा।",
        "te": "కార్డులో ఉన్న కుటుంబ సభ్యులెవరైనా రావచ్చు. షాపులో వారి వేలిముద్ర తీసుకుంటారు.",
        "en": "Any family member on the card can come. Their fingerprint is taken at the shop.",
    },
    "full_name": {
        "hi": "आपका वही नाम जो आधार कार्ड पर लिखा है।",
        "te": "మీ ఆధార్ కార్డులో ఉన్న పేరే చెప్పండి.",
        "en": "Your name exactly as it is written on your Aadhaar card.",
    },
    "husband_name": {
        "hi": "आपके पति का नाम, जैसा मृत्यु प्रमाण पत्र पर लिखा है।",
        "te": "మీ భర్త పేరు, మరణ ధృవీకరణ పత్రంలో ఉన్నట్లు.",
        "en": "Your late husband's name, as it is written on the death certificate.",
    },
    "guardian_name": {
        "hi": "सरकारी फ़ॉर्म में पिता या पति का नाम लिखना होता है। जिसका नाम आपके आधार पर है, वह बताइए।",
        "te": "ప్రభుత్వ ఫారంలో తండ్రి లేదా భర్త పేరు రాయాలి. మీ ఆధార్‌లో ఎవరి పేరు ఉందో అది చెప్పండి.",
        "en": "Government forms ask for a father's or husband's name. Say the one printed on your Aadhaar.",
    },
    "death_date": {
        "hi": "जिस दिन आपके पति का देहांत हुआ, वह तारीख। यह मृत्यु प्रमाण पत्र पर लिखी होती है। पूरी याद न हो तो महीना और साल बताइए।",
        "te": "మీ భర్త మరణించిన రోజు. ఇది మరణ ధృవీకరణ పత్రంలో ఉంటుంది. గుర్తు లేకపోతే నెల, సంవత్సరం చెప్పండి.",
        "en": "The day your husband passed away. It is on the death certificate. If you don't remember the day, say the month and year.",
    },
    "disability_type": {
        "hi": "जो आपके दिव्यांग प्रमाण पत्र में लिखा है, या अपने शब्दों में बताइए कि क्या मुश्किल है। ऑपरेटर प्रमाण पत्र से मिलान करेंगे।",
        "te": "మీ ధృవీకరణ పత్రంలో రాసినది, లేదా మీ మాటల్లో ఏ ఇబ్బంది ఉందో చెప్పండి. ఆపరేటర్ పత్రంతో సరిచూస్తారు.",
        "en": "What your disability certificate says, or in your own words what is difficult for you. The operator will match it with the certificate.",
    },
    "age": {
        "hi": "आपकी आज की उम्र, सालों में। पक्का न पता हो तो अंदाज़ा बताइए, कागज़ों से जाँच हो जाएगी।",
        "te": "ఈ రోజు మీ వయస్సు, సంవత్సరాలలో. సరిగ్గా తెలియకపోతే సుమారుగా చెప్పండి, పత్రాలతో సరిచూస్తారు.",
        "en": "How old you are today, in years. If you are not sure, a close guess is fine; the documents will confirm it.",
    },
    "village": {
        "hi": "जिस गाँव या शहर में आप अभी रहती हैं।",
        "te": "మీరు ఇప్పుడు ఉంటున్న గ్రామం లేదా పట్టణం.",
        "en": "The village or town where you live now.",
    },
    "district": {
        "hi": "आपका ज़िला। यह आधार कार्ड के पते में लिखा होता है।",
        "te": "మీ జిల్లా. ఇది ఆధార్ కార్డు చిరునామాలో ఉంటుంది.",
        "en": "Your district. It is in the address on your Aadhaar card.",
    },
    "mobile": {
        "hi": "कोई भी मोबाइल नंबर जिस पर आपको या घर वालों को खबर मिल सके। बटन से भी दबा सकती हैं।",
        "te": "మీకు లేదా ఇంట్లో వారికి సమాచారం అందే ఏ మొబైల్ నంబర్ అయినా. బటన్లతో కూడా నొక్కవచ్చు.",
        "en": "Any mobile number where you or your family can get updates. You can also type it on the keypad.",
    },
    "aadhaar": {
        "hi": "आधार कार्ड पर बारह अंकों का नंबर होता है, चार-चार के तीन हिस्सों में। हम पूरा नंबर नहीं रखते, सिर्फ़ आख़िरी चार अंक।",
        "te": "ఆధార్ కార్డులో నాలుగు నాలుగు అంకెలుగా పన్నెండు అంకెల నంబర్ ఉంటుంది. మేము పూర్తి నంబర్ దాచుకోము, చివరి నాలుగు అంకెలు మాత్రమే.",
        "en": "Your Aadhaar card has a twelve-digit number in three groups of four. We do not keep the full number, only the last four digits.",
    },
    "bank_account": {
        "hi": "पेंशन का पैसा इसी खाते में आएगा। खाता नंबर बैंक पासबुक के पहले पन्ने पर लिखा होता है।",
        "te": "పింఛను డబ్బు ఈ ఖాతాలోకి వస్తుంది. ఖాతా నంబర్ పాస్‌బుక్ మొదటి పేజీలో ఉంటుంది.",
        "en": "The pension money is paid into this account. The number is on the first page of your bank passbook.",
    },
    "ifsc": {
        "hi": "IFSC आपकी बैंक शाखा का ग्यारह अक्षरों का कोड है, ताकि पैसा सही शाखा में जाए। यह पासबुक के पहले पन्ने पर, खाता नंबर के पास लिखा होता है।",
        "te": "IFSC అంటే మీ బ్యాంక్ శాఖకు ఉండే పదకొండు అక్షరాల కోడ్, డబ్బు సరైన శాఖకు వెళ్ళడానికి. ఇది పాస్‌బుక్ మొదటి పేజీలో, ఖాతా నంబర్ దగ్గర ఉంటుంది.",
        "en": "IFSC is the eleven-character code of your bank branch, so the money reaches the right branch. It is on the first page of your passbook, near the account number.",
    },
}
for _f in FIELDS:
    _f["help"] = FIELD_HELP[_f["id"]]

FIELD_BY_ID = {f["id"]: f for f in FIELDS}
DOC_BY_ID = {d["id"]: d for d in DOCUMENTS}

# What each working scheme asks, in order. Minimum age is checked again on the form's age field.
FLOWS = {
    "widow_pension": {
        "eligibility": WIDOW_ELIGIBILITY,
        "fields": ["full_name", "husband_name", "death_date", "age", "village", "district", "mobile", "aadhaar", "bank_account", "ifsc"],
        "documents": ["aadhaar_card", "death_certificate", "passbook"],
        "min_age": 18,
    },
    "old_age_pension": {
        "eligibility": OLD_AGE_ELIGIBILITY,
        "fields": ["full_name", "guardian_name", "age", "village", "district", "mobile", "aadhaar", "bank_account", "ifsc"],
        "documents": ["aadhaar_card", "age_proof", "passbook"],
        "min_age": 60,
    },
}
FLOWS["disability_pension"] = {
    "eligibility": DISABILITY_ELIGIBILITY,
    "fields": ["full_name", "guardian_name", "disability_type", "age", "village", "district", "mobile", "aadhaar", "bank_account", "ifsc"],
    "documents": ["aadhaar_card", "disability_certificate", "passbook"],
    "min_age": 18,
}
# Ration pickup: no eligibility questions (they already have a card); the answer is a queue number and a time.
FLOWS["ration_card"] = {
    "eligibility": [],
    "fields": ["ration_shop", "ration_card_no", "head_name", "visitor_name"],
    "documents": ["ration_card_doc"],
    "min_age": 0,
    "queue": True,
    "consent": {
        "hi": "राशन का टोकन बनाने के लिए मैं चार बातें पूछूँगी: दुकान नंबर, राशन कार्ड नंबर, मुखिया का नाम, और कौन लेने आएगा। "
              "यह जानकारी सिर्फ़ राशन दुकान को दिखेगी। क्या आप तैयार हैं?",
        "te": "రేషన్ టోకెన్ కోసం నాలుగు విషయాలు అడుగుతాను: షాపు నంబర్, రేషన్ కార్డు నంబర్, కుటుంబ పెద్ద పేరు, ఎవరు తీసుకోవడానికి వస్తారు. "
              "ఈ వివరాలు రేషన్ షాపుకు మాత్రమే కనిపిస్తాయి. సిద్ధమా?",
        "en": "For your ration token I will ask four things: the shop number, the ration card number, the head of the family, "
              "and who will come to collect. Only the ration shop sees this. Shall we start?",
    },
}
# Ration first: it is what most people come for.
SCHEMES = {"ration_card": SCHEMES.pop("ration_card"), **SCHEMES}
# The first question: "Which application are you here for?" Key 1-4 on the phone, a button on screens.
SERVICE_MENU = [
    {"key": "1", "id": "ration_card", "icon": "🍚"},
    {"key": "2", "id": "old_age_pension", "icon": "👵"},
    {"key": "3", "id": "disability_pension", "icon": "♿"},
    {"key": "4", "id": "widow_pension", "icon": "🤍"},
]
MENU_BY_KEY = {m["key"]: m["id"] for m in SERVICE_MENU}

for _k, _flow in FLOWS.items():
    SCHEMES[_k]["available"] = True


def scheme_fields(scheme: str) -> list[dict]:
    return [FIELD_BY_ID[i] for i in FLOWS[scheme]["fields"]]


def scheme_docs(scheme: str) -> list[dict]:
    return [DOC_BY_ID[i] for i in FLOWS[scheme]["documents"]]


def public_config():
    return {
        "schemes": {
            k: {
                "name": v["name"],
                "available": k in FLOWS,
                **({"eligibility": FLOWS[k]["eligibility"], "fields": FLOWS[k]["fields"],
                    "documents": FLOWS[k]["documents"], "min_age": FLOWS[k]["min_age"],
                    "queue": bool(FLOWS[k].get("queue")), "consent": FLOWS[k].get("consent")} if k in FLOWS else {}),
            }
            for k, v in SCHEMES.items()
        },
        "fields": FIELDS,
        "documents": DOCUMENTS,
        "menu": [{**m, "name": SCHEMES[m["id"]]["name"]} for m in SERVICE_MENU],
    }
