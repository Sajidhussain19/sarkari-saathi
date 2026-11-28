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
    {"id": "age_proof", "icon": "🎂", "label": {"hi": "उम्र का प्रमाण (वोटर कार्ड या जन्म प्रमाण पत्र)", "te": "వయస్సు రుజువు (ఓటర్ కార్డు లేదా జనన ధృవీకరణ)", "en": "Age proof (voter card or birth certificate)"}},
    {"id": "passbook", "icon": "🏦", "label": {"hi": "बैंक पासबुक का पहला पन्ना", "te": "బ్యాంక్ పాస్‌బుక్ మొదటి పేజీ", "en": "First page of bank passbook"}},
]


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
                    "documents": FLOWS[k]["documents"], "min_age": FLOWS[k]["min_age"]} if k in FLOWS else {}),
            }
            for k, v in SCHEMES.items()
        },
        "fields": FIELDS,
        "documents": DOCUMENTS,
    }
