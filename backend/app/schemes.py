"""Scheme catalogue and the widow-pension form definition.

Every prompt exists in Hindi (hi), Telugu (te) and English (en).
The prototype supports one scheme end to end (widow pension); the
scheme finder recognises four more and says they are coming soon.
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
        "available": False,
        "keywords": ["budhapa", "old age", "vridha", "बुढ़ापा", "वृद्धा", "बुजुर्ग", "వృద్ధాప్య", "ముసలి"],
    },
    "ration_card": {
        "name": {"hi": "राशन कार्ड", "te": "రేషన్ కార్డు", "en": "Ration Card"},
        "available": False,
        "keywords": ["ration", "राशन", "రేషన్"],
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

ELIGIBILITY = [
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

# type: text | name | date | age | phone | aadhaar | account | ifsc
FIELDS = [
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
    {"id": "aadhaar_card", "icon": "🪪", "label": {"hi": "आधार कार्ड", "te": "ఆధార్ కార్డు", "en": "Aadhaar card"}},
    {"id": "death_certificate", "icon": "📄", "label": {"hi": "पति का मृत्यु प्रमाण पत्र", "te": "భర్త మరణ ధృవీకరణ పత్రం", "en": "Husband's death certificate"}},
    {"id": "passbook", "icon": "🏦", "label": {"hi": "बैंक पासबुक का पहला पन्ना", "te": "బ్యాంక్ పాస్‌బుక్ మొదటి పేజీ", "en": "First page of bank passbook"}},
]


def public_config():
    return {
        "schemes": {k: {"name": v["name"], "available": v["available"]} for k, v in SCHEMES.items()},
        "eligibility": ELIGIBILITY,
        "fields": FIELDS,
        "documents": DOCUMENTS,
    }
