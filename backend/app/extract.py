"""Rule-based understanding of spoken answers.

This is the no-key fallback (and the safety net behind the LLM path).
It handles Hindi, Telugu and English, in Devanagari, Telugu or Latin
script, including code-mixed speech like "mera naam Kamla Devi hai".
"""
from __future__ import annotations

import re
import unicodedata
from datetime import date

from .schemes import SCHEMES, PENSION_WORDS

# --------------------------------------------------------------------------
# Number words
# --------------------------------------------------------------------------
_HI_DEVA = (
    "शून्य एक दो तीन चार पांच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस "
    "बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस "
    "पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस "
    "सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ "
    "इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर "
    "पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी "
    "अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे"
).split()

NUM_WORDS: dict[str, int] = {w: i for i, w in enumerate(_HI_DEVA)}
NUM_WORDS.update({
    # Devanagari spelling variants
    "पाँच": 5, "छः": 6, "छे": 6, "छै": 6, "पन्द्रह": 15, "सौ": 100, "ज़ीरो": 0, "जीरो": 0,
    # Roman Hindi
    "shunya": 0, "ek": 1, "do": 2, "teen": 3, "tin": 3, "char": 4, "chaar": 4, "paanch": 5, "panch": 5,
    "chhe": 6, "che": 6, "chah": 6, "chhah": 6, "saat": 7, "sat": 7, "aath": 8, "ath": 8, "nau": 9, "nao": 9,
    "das": 10, "gyarah": 11, "gyara": 11, "barah": 12, "bara": 12, "terah": 13, "tera": 13, "chaudah": 14,
    "chauda": 14, "pandrah": 15, "pandra": 15, "solah": 16, "sola": 16, "satrah": 17, "satra": 17,
    "atharah": 18, "athara": 18, "unnis": 19, "unees": 19, "bees": 20, "bis": 20, "ikkis": 21, "bais": 22,
    "teis": 23, "chaubis": 24, "chaubees": 24, "pachchis": 25, "pachees": 25, "chhabbis": 26, "sattais": 27,
    "atthais": 28, "untis": 29, "tees": 30, "tis": 30, "paintis": 35, "chalis": 40, "chaalis": 40,
    "paintalis": 45, "pachas": 50, "pachaas": 50, "pachpan": 55, "saath": 60, "sath": 60, "painsath": 65,
    "sattar": 70, "pachattar": 75, "pachhattar": 75, "assi": 80, "pachasi": 85, "nabbe": 90,
    # English
    "zero": 0, "oh": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
    "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20,
    "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
    # Telugu
    "సున్నా": 0, "ఒకటి": 1, "ఒక": 1, "రెండు": 2, "మూడు": 3, "నాలుగు": 4, "ఐదు": 5, "అయిదు": 5, "ఆరు": 6,
    "ఏడు": 7, "ఎనిమిది": 8, "తొమ్మిది": 9, "పది": 10, "ఇరవై": 20, "ముప్పై": 30, "నలభై": 40, "యాభై": 50,
    "అరవై": 60, "డెబ్బై": 70, "ఎనభై": 80, "తొంభై": 90,
})
MULTIPLIERS = {
    "sau": 100, "so": 100, "hundred": 100, "सौ": 100, "వంద": 100, "వందల": 100,
    "hazaar": 1000, "hazar": 1000, "hajar": 1000, "thousand": 1000, "हज़ार": 1000, "हजार": 1000,
    "వేలు": 1000, "వేల": 1000, "వెయ్యి": 1000,
}
REPEATERS = {"double": 2, "triple": 3, "डबल": 2, "ट्रिपल": 3, "డబుల్": 2, "ట్రిపుల్": 3}

# More ways people (and speech engines) write numbers. Digit words first: these matter most,
# because phone, Aadhaar and account numbers are spoken one digit at a time.
_MORE_DIGITS = {
    0: "సున్నా సున్న సున సొన్న సున్నం శూన్యం జీరో జిరో sunna sunnaa suna soonna sunnah sunnam shunyam sunya soonya "
       "zeero jeero ज़ीरो जीरो शून्य",
    1: "ఒకటి ఒక్కటి ఒకటీ ఒక్కటీ వన్ okati okkati okate okkate okati okatee okathi okkathi wan वन",
    2: "రెండు రెండూ రెండో రెండ్ టూ rendu rendoo rendhu randu rendo tu टू",
    3: "మూడు మూడూ మూడో త్రీ mudu moodu moodoo mudhu moodhu mooddu muudu thri tri थ्री",
    4: "నాలుగు నాలుగూ నాల్గు నాలుగో ఫోర్ nalugu naalugu nalgu naalgu nalugoo naluggu nalagu phor फोर फ़ोर",
    5: "ఐదు ఐదూ అయిదు అయిదూ ఐదో ఫైవ్ aidu aidhu ayidu ayidhu aydu aidhoo aidoo ayduu faiv phaiv फाइव फ़ाइव फाईव",
    6: "ఆరు ఆరూ ఆరో సిక్స్ aaru aru aaroo aaru aarru siks सिक्स",
    7: "ఏడు ఏడూ యేడు ఏడో సెవెన్ సెవన్ yedu edu eedu yedhu edhu yeadu eadu yedoo sevan seven सेवन सेवेन",
    8: "ఎనిమిది ఎనమిది ఎనిమిదీ ఎనిమిధి ఎనిమది ఎయిట్ ఏట్ enimidi enimidhi enmidi yenimidi enamidi enimadi "
       "enimidhi yenumidi enumidi eight eit ait एट एइट",
    9: "తొమ్మిది తొమిది తొమ్మిదీ తొమ్మది తొమ్మిధి నైన్ tommidi thommidi tommidhi thommidhi tomidi thomidi "
       "tommadi thommadi tomidhi nain नाइन नाईन",
}
for _d, _ws in _MORE_DIGITS.items():
    for _w in _ws.split():
        NUM_WORDS.setdefault(_w, _d)
NUM_WORDS.update({
    # Telugu 10-19 and tens, in Telugu script and romanised
    "పది": 10, "పదకొండు": 11, "పన్నెండు": 12, "పదమూడు": 13, "పధ్నాలుగు": 14, "పద్నాలుగు": 14, "పదిహేను": 15,
    "పదహారు": 16, "పదిహేడు": 17, "పద్దెనిమిది": 18, "పందొమ్మిది": 19, "ఇరువై": 20, "నలబై": 40, "యాబై": 50,
    "డెబ్బయి": 70, "ఎనబై": 80, "తొంబై": 90, "అరవయి": 60,
    "padi": 10, "padakondu": 11, "pannendu": 12, "padamudu": 13, "padnalugu": 14, "padihenu": 15, "padaharu": 16,
    "padihedu": 17, "paddenimidi": 18, "pandommidi": 19, "iravai": 20, "iruvai": 20, "muppai": 30, "muppy": 30,
    "nalabhai": 40, "nalabai": 40, "yabhai": 50, "yaabhai": 50, "yabai": 50, "aravai": 60, "aravay": 60,
    "debbai": 70, "debbhai": 70, "enabhai": 80, "enabai": 80, "tombhai": 90, "tombai": 90, "thombai": 90,
})
# Only inside a number answer: English words a speech engine writes for digits.
_SOUNDALIKE = {"for": 4, "fore": 4, "to": 2, "too": 2, "won": 1, "ate": 8, "free": 3, "tree": 3, "nein": 9, "o": 0}
_TE_VOWEL_SIGN = {"ా": "ఆ", "ి": "ఇ", "ీ": "ఈ", "ు": "ఉ", "ూ": "ఊ", "ె": "ఎ", "ే": "ఏ", "ై": "ఐ", "ొ": "ఒ", "ో": "ఓ"}
_TE_RE = re.compile(r"[ఀ-౿]")


def _digit_vocab() -> dict[str, int]:
    """Number words below 100 used to split run-together speech, plus Telugu stems ('ఎనిమిద' of 'ఎనిమిది')."""
    v = {w: n for w, n in NUM_WORDS.items() if 0 <= n <= 99 and len(w) >= 2}
    for w, n in list(v.items()):
        if _TE_RE.search(w) and w[-1] in _TE_VOWEL_SIGN and len(w) >= 3:
            v.setdefault(w[:-1], n)  # stem, for sandhi: తొమ్మిద+ెనిమిది
    return v


def _lev(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def _split_glued(tok: str, vocab: dict[str, int]) -> list[int] | None:
    """'తొమ్మిదెనిమిది' -> [9, 8], 'ninefive' -> [9, 5]. None unless the whole token is digit words."""
    best: dict[int, list[int]] = {0: []}
    for i in range(len(tok)):
        if i not in best:
            continue
        rest = tok[i:]
        if rest[0] in _TE_VOWEL_SIGN:  # vowel merged into the next word: ె -> ఎ
            rest = _TE_VOWEL_SIGN[rest[0]] + rest[1:]
        for w, n in vocab.items():
            if rest.startswith(w):
                j = i + len(w)
                # a stem must be followed by a merged vowel sign, or end the token after its word
                if j not in best or len(best[j]) > len(best[i]) + 1:
                    best[j] = best[i] + [n]
    vals = best.get(len(tok)) if len(tok) in best and best[len(tok)] else None
    return _pair_tens(vals) if vals else None


def _pair_tens(vals: list[int]) -> list[int]:
    """[60, 8] -> [68]: a tens word followed by a digit is one number."""
    out: list[int] = []
    for v in vals:
        if out and 20 <= out[-1] <= 90 and out[-1] % 10 == 0 and 1 <= v <= 9:
            out[-1] += v
        else:
            out.append(v)
    return out


def _number_values(tok: str, loose: bool, vocab: dict[str, int] | None = None) -> list[int] | None:
    """Values one spoken token stands for, or None if it is not a number."""
    if tok in NUM_WORDS:
        return [NUM_WORDS[tok]]
    if loose and tok in _SOUNDALIKE:
        return [_SOUNDALIKE[tok]]
    vocab = vocab or _digit_vocab()
    glued = _split_glued(tok, vocab)
    if glued:
        return glued
    if _TE_RE.search(tok):
        # Telugu suffix glued on: 'ఎనిమిదేళ్ళు' (eight years), 'రెండుకి'
        for w in sorted(vocab, key=len, reverse=True):
            if len(w) >= 3 and tok.startswith(w) and _TE_RE.search(w):
                return [vocab[w]]
        return None
    if loose and tok.isalpha() and len(tok) >= 4:
        # Romanised words heard slightly differently: 'tomidhi', 'enimdi', 'naalgu'
        cands = [(w, n) for w, n in NUM_WORDS.items() if w.isascii() and w.isalpha() and len(w) >= 4]
        scored = sorted((_lev(tok, w), -len(w), n) for w, n in cands)
        if scored:
            d, _, n = scored[0]
            if d <= (1 if len(tok) < 7 else 2):
                return [n]
    return None


# Devanagari / Telugu digits -> ASCII
_DIGIT_MAP = {ord(c): str(i) for i, c in enumerate("०१२३४५६७८९")}
_DIGIT_MAP.update({ord(c): str(i) for i, c in enumerate("౦౧౨౩౪౫౬౭౮౯")})


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFC", text or "")
    text = text.translate(_DIGIT_MAP)
    text = text.replace("़", "़")  # keep nukta
    return re.sub(r"\s+", " ", text).strip()


def _tokens(text: str) -> list[str]:
    return [t for t in re.split(r"[\s,.;:!?।\-/]+", normalize(text).lower()) if t]


def digits_from_speech(text: str, loose: bool = False) -> str:
    """Spoken digits to a digit string, in Telugu, Hindi or English, any script.

    'తొమ్మిది ఎనిమిది డబుల్ ఏడు' -> '9877', 'okati rendu mudu' -> '123', 'నైన్ ఫైవ్' -> '95',
    'తొంభై ఎనిమిది' -> '98' (a tens word followed by a digit is one pair), '98765 43210' -> '9876543210'.
    loose=True (inside a number answer) also accepts sound-alikes like 'for' = 4."""
    vocab = _digit_vocab()
    out: list[str] = []
    repeat = 1
    pending_tens: int | None = None
    for tok in _tokens(text):
        if tok in REPEATERS:
            repeat = REPEATERS[tok]
            continue
        if tok.isdigit():
            vals = None
            chunk = tok[0] * (repeat - 1) + tok
        else:
            vals = _number_values(tok, loose, vocab)
            if vals is None:
                d = re.sub(r"\D", "", tok)  # mixed token like "98765abc" -> keep the digits
                if not d:
                    repeat = 1
                    continue
                chunk = d
            else:
                chunk = None
        if pending_tens is not None:
            if vals and len(vals) >= 1 and 1 <= vals[0] <= 9:
                out[-1] = str(pending_tens + vals[0])  # 'తొంభై ఎనిమిది' -> 98
                vals = vals[1:]
                pending_tens = None
                if not vals:
                    repeat = 1
                    continue
            pending_tens = None
        if chunk is not None:
            out.append(chunk)
        else:
            for k, v in enumerate(vals):
                if v >= 100:
                    continue
                out.append(str(v) * (repeat if k == 0 else 1))
                if 20 <= v <= 90 and v % 10 == 0 and k == len(vals) - 1:
                    pending_tens = v
        repeat = 1
    return "".join(out)


def compose_number(tokens: list[str]) -> int | None:
    """'do hazaar chaubis' -> 2024, 'pachpan' -> 55, 'అరవై ఎనిమిది' / 'aravai enimidi' -> 68, '1985' -> 1985."""
    vocab = _digit_vocab()
    total, current, seen = 0, 0, False
    for tok in tokens:
        if tok.isdigit():
            current += int(tok)
            seen = True
        elif tok in MULTIPLIERS:
            m = MULTIPLIERS[tok]
            current = max(current, 1) * m
            if m >= 1000:
                total += current
                current = 0
            seen = True
        else:
            vals = _number_values(tok, False, vocab)
            if vals:
                current += sum(vals)
                seen = True
    return total + current if seen else None


# --------------------------------------------------------------------------
# Yes / no / commands / intent
# --------------------------------------------------------------------------
YES = {
    "haan", "han", "ha", "haa", "ji", "jee", "yes", "yeah", "yep", "sahi", "theek", "thik", "bilkul", "correct",
    "right", "ok", "okay", "हाँ", "हां", "हा", "जी", "सही", "ठीक", "बिल्कुल", "हाँजी", "అవును", "ఔను", "సరే",
    "సరి", "అవునండి", "కరెక్ట్", "హా",
}
NO = {
    "nahi", "nahin", "nai", "na", "no", "nope", "galat", "wrong", "नहीं", "नही", "ना", "गलत", "ग़लत",
    "కాదు", "లేదు", "వద్దు", "తప్పు", "లేరు",
}
COMMANDS = {
    "back": {"wapas", "vapas", "back", "peeche", "pichhe", "वापस", "पीछे", "వెనక్కి", "వెనుకకు"},
    "repeat": {"dobara", "phir", "repeat", "again", "दोबारा", "फिर", "మళ్ళీ", "మళ్లీ"},
    "help": {"samajh", "help", "madad", "समझ", "मदद", "అర్థం", "సహాయం"},
}


def parse_yes_no(text: str) -> bool | None:
    toks = _tokens(text)
    # "nahi" anywhere wins over "ji" ("ji nahi")
    if any(t in NO for t in toks):
        return False
    if any(t in YES for t in toks):
        return True
    joined = " ".join(toks)
    if "ठीक है" in joined or "theek hai" in joined:
        return True
    return None


# "What does that mean?" / "IFSC kya hai?" / "ఐఎఫ్ఎస్సీ అంటే ఏమిటి?"
_HELP_PHRASES = (
    "kya hai", "kya hota", "kya matlab", "matlab kya", "samajh nahi", "samjha nahi", "nahi samjhi",
    "क्या है", "क्या होता", "मतलब", "समझ नहीं", "समझी नहीं", "समझा नहीं", "मदद", "madad", "help",
    "what is", "what's", "what does", "meaning", "i don't understand", "dont understand", "don't know what",
    "అంటే ఏమిటి", "అంటే ఏంటి", "అర్థం కాలేదు",
    # "I don't know" / "skip" is a call for help, not an answer
    "i don't know", "i dont know", "don't know", "dont know", "no idea", "not sure", "skip",
    "pata nahi", "pata nahin", "nahi pata", "maloom nahi", "पता नहीं", "नहीं पता", "मालूम नहीं", "नहीं मालूम",
    "తెలియదు", "తెలీదు", "తెలియట్లేదు", "గుర్తు లేదు", "అర్థం కాలే", "ఏమిటి అది", "సహాయం",
)


def detect_command(text: str) -> str | None:
    toks = set(_tokens(text))
    joined = normalize(text).lower()
    if any(p in joined for p in _HELP_PHRASES):
        return "help"
    for cmd, words in COMMANDS.items():
        if cmd == "help":
            continue
        if toks & words:
            return cmd
    return None


def is_correction(text: str) -> bool:
    """'No, it is sixty two' carries a new answer; a bare 'no' does not."""
    fillers = {"hai", "है", "ji", "जी", "its", "it", "is", "it's", "that", "sir", "madam", "nahi", "ఇది", "అది",
               "galat", "गलत", "ग़लत", "wrong", "తప్పు", "not", "correct", "sahi", "सही", "ye", "yeh", "यह", "वो"}
    rest = [t for t in _tokens(text) if t not in NO and t not in YES and t not in fillers]
    return parse_yes_no(text) is False and any(t.isdigit() or t in NUM_WORDS or len(t) > 2 for t in rest)


def detect_intent(text: str) -> dict:
    t = normalize(text).lower()
    scores = {}
    for key, s in SCHEMES.items():
        hits = sum(1 for kw in s["keywords"] if kw.lower() in t)
        if hits:
            scores[key] = hits
    if scores:
        best = max(scores, key=scores.get)
        return {"scheme": best, "confidence": min(1.0, 0.6 + 0.2 * scores[best])}
    if any(w.lower() in t for w in PENSION_WORDS):
        # "pension chahiye" with no other clue: offer widow pension, lower confidence
        return {"scheme": "widow_pension", "confidence": 0.5}
    return {"scheme": None, "confidence": 0.0}


# --------------------------------------------------------------------------
# Field extraction
# --------------------------------------------------------------------------
_NAME_FILLERS = [
    r"mera naam", r"meri naam", r"mere pati ka naam", r"pati ka naam", r"unka naam", r"naam", r"hai", r"tha",
    r"था", r"मेरा नाम", r"मेरे पति का नाम", r"पति का नाम", r"उनका नाम", r"नाम", r"है", r"जी",
    r"my name is", r"my husband'?s name (?:is|was)", r"his name (?:is|was)", r"name is", r"i am", r"it is", r"it was",
    r"నా పేరు", r"మా ఆయన పేరు", r"నా భర్త పేరు", r"ఆయన పేరు", r"పేరు",
    # greetings and honorifics that are not part of the name
    r"नमस्ते", r"नमस्कार", r"namaste", r"तो", r"అండీ", r"అండి", r"andi", r"గారు", r"garu", r"నమస్కారం",
]
_TEXT_FILLERS = _NAME_FILLERS + [
    r"main", r"mai", r"mein", r"me", r"rehti hoon", r"rehti hu", r"rahti hoon", r"gaon", r"gaanv", r"jila", r"zila",
    r"district", r"village", r"town", r"i live in", r"live in", r"from",
    r"मैं", r"में", r"रहती हूँ", r"रहती हूं", r"रहती हु", r"गाँव", r"गांव", r"ज़िला", r"जिला", r"शहर",
    r"మేము", r"నేను", r"లో ఉంటాను", r"ఉంటాను", r"గ్రామం", r"జిల్లా", r"ఊరు",
]
_NAME_FILLERS_RE = [re.compile(rf"(?<!\w){p}(?!\w)", re.I) for p in sorted(_NAME_FILLERS, key=len, reverse=True)]
_TEXT_FILLERS_RE = [re.compile(rf"(?<!\w){p}(?!\w)", re.I) for p in sorted(_TEXT_FILLERS, key=len, reverse=True)]


def _strip(text: str, patterns) -> str:
    t = normalize(text)
    for p in patterns:
        t = p.sub(" ", t)
    t = re.sub(r"[\"'“”.,!?।]+", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    if re.fullmatch(r"[A-Za-z .]+", t or ""):
        t = " ".join(w.capitalize() for w in t.split())
    return t


MONTHS = {
    1: ["january", "jan", "janvari", "janwari", "जनवरी", "జనవరి"],
    2: ["february", "feb", "farvari", "farwari", "fervari", "फ़रवरी", "फरवरी", "ఫిబ్రవరి"],
    3: ["march", "mar", "मार्च", "మార్చి", "మార్చ్"],
    4: ["april", "apr", "aprail", "अप्रैल", "ఏప్రిల్"],
    5: ["may", "mai", "मई", "మే"],
    6: ["june", "jun", "joon", "जून", "జూన్"],
    7: ["july", "jul", "julai", "जुलाई", "జూలై", "జులై"],
    8: ["august", "aug", "agast", "अगस्त", "ఆగస్టు", "ఆగస్ట్"],
    9: ["september", "sept", "sep", "sitambar", "सितंबर", "सितम्बर", "సెప్టెంబర్"],
    10: ["october", "oct", "aktubar", "अक्टूबर", "అక్టోబర్"],
    11: ["november", "nov", "navambar", "नवंबर", "नवम्बर", "నవంబర్"],
    12: ["december", "dec", "disambar", "दिसंबर", "दिसम्बर", "డిసెంబర్"],
}
_MONTH_LOOKUP = {w: m for m, ws in MONTHS.items() for w in ws}


def parse_date(text: str, today: date | None = None) -> str | None:
    today = today or date.today()
    t = normalize(text).lower()
    m = re.search(r"(\d{1,2})\s*[/\-.]\s*(\d{1,2})\s*[/\-.]\s*(\d{2,4})", t)
    if m:
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
    else:
        toks = _tokens(t)
        idx = next((i for i, tok in enumerate(toks) if tok in _MONTH_LOOKUP), None)
        if idx is None:
            return None
        mo = _MONTH_LOOKUP[toks[idx]]
        d = compose_number([x for x in toks[:idx] if x not in ("tarikh", "तारीख", "తేదీ", "the", "on", "ko", "को")][-2:]) or 1
        y = compose_number(toks[idx + 1:])
        if y is None:
            y = today.year
    if y < 100:
        y += 2000 if y <= today.year % 100 else 1900
    try:
        value = date(y, mo, d)
    except ValueError:
        return None
    if value > today or value.year < 1950:
        return None
    return value.isoformat()


_HI_LETTERS = {
    "ए": "A", "बी": "B", "सी": "C", "डी": "D", "ई": "E", "एफ": "F", "एफ़": "F", "जी": "G", "एच": "H", "आई": "I",
    "जे": "J", "के": "K", "एल": "L", "एम": "M", "एन": "N", "ओ": "O", "पी": "P", "क्यू": "Q", "आर": "R",
    "एस": "S", "टी": "T", "यू": "U", "वी": "V", "डब्ल्यू": "W", "एक्स": "X", "वाई": "Y", "ज़ेड": "Z", "जेड": "Z",
    "ఏ": "A", "బి": "B", "బీ": "B", "సి": "C", "సీ": "C", "డి": "D", "డీ": "D", "ఐ": "I", "ఎన్": "N",
    "ఎస్": "S", "కె": "K", "కే": "K", "ఎల్": "L", "ఎం": "M", "పి": "P", "పీ": "P", "ఆర్": "R", "టి": "T",
    "యు": "U", "వి": "V", "హెచ్": "H", "జి": "G", "జీ": "G", "ఎఫ్": "F", "ఈ": "E", "ఓ": "O",
}
_EN_LETTER_WORDS = {"bee": "B", "see": "C", "dee": "D", "eff": "F", "jay": "J", "kay": "K", "pee": "P",
                    "cue": "Q", "are": "R", "tee": "T", "you": "U", "vee": "V", "ex": "X", "why": "Y", "zed": "Z"}


def parse_ifsc(text: str) -> str:
    out = []
    for tok in _tokens(text):
        up = tok.upper()
        if tok in _HI_LETTERS:
            out.append(_HI_LETTERS[tok])
        elif tok in _EN_LETTER_WORDS:
            out.append(_EN_LETTER_WORDS[tok])
        elif tok in NUM_WORDS and NUM_WORDS[tok] < 10 and not re.fullmatch(r"[a-z]", tok):
            out.append(str(NUM_WORDS[tok]))
        elif re.fullmatch(r"[A-Z0-9]+", up):
            out.append(up)
    code = "".join(out)
    if len(code) >= 5 and code[4] == "O":
        code = code[:4] + "0" + code[5:]
    return code


# --------------------------------------------------------------------------
# Validators (shared by rule path and LLM path)
# --------------------------------------------------------------------------
# Aadhaar numbers end in a Verhoeff check digit, so one misheard or swapped digit is caught.
_V_D = [[0, 1, 2, 3, 4, 5, 6, 7, 8, 9], [1, 2, 3, 4, 0, 6, 7, 8, 9, 5], [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
        [3, 4, 0, 1, 2, 8, 9, 5, 6, 7], [4, 0, 1, 2, 3, 9, 5, 6, 7, 8], [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
        [6, 5, 9, 8, 7, 1, 0, 4, 3, 2], [7, 6, 5, 9, 8, 2, 1, 0, 4, 3], [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
        [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]]
_V_P = [[0, 1, 2, 3, 4, 5, 6, 7, 8, 9], [1, 5, 7, 6, 2, 8, 3, 0, 9, 4], [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
        [8, 9, 1, 6, 0, 4, 3, 5, 2, 7], [9, 4, 5, 3, 1, 2, 6, 8, 7, 0], [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
        [2, 7, 9, 3, 8, 0, 6, 4, 1, 5], [7, 0, 4, 6, 9, 1, 3, 2, 5, 8]]


def verhoeff_ok(num: str) -> bool:
    c = 0
    for i, ch in enumerate(reversed(num)):
        c = _V_D[c][_V_P[i % 8][int(ch)]]
    return c == 0

def validate(ftype: str, value) -> str | None:
    """Return an error code, or None if the value is acceptable."""
    if value in (None, ""):
        return "empty"
    v = str(value)
    if ftype == "name":
        if len(v) < 2 or re.search(r"\d", v):
            return "bad_name"
    elif ftype == "text":
        if len(v) < 2:
            return "empty"
    elif ftype == "age":
        if not v.isdigit() or not (18 <= int(v) <= 120):
            return "bad_age"
    elif ftype == "phone":
        if not re.fullmatch(r"[6-9]\d{9}", v):
            return "bad_phone"
    elif ftype == "aadhaar":
        if re.fullmatch(r"[01]\d{11}", v):
            return "bad_aadhaar_start"  # real Aadhaar numbers never start with 0 or 1
        if not re.fullmatch(r"[2-9]\d{11}", v):
            return "bad_aadhaar"
        if not verhoeff_ok(v):
            return "bad_aadhaar_check"
    elif ftype == "account":
        if not re.fullmatch(r"\d{9,18}", v):
            return "bad_account"
    elif ftype in ("shop", "card", "id"):
        # State formats vary. Reject placeholders without assuming a national length.
        if ftype == "card" and (len(v) < 2 or len(set(v)) == 1):
            return "bad_card"
        if ftype == "shop" and v.strip("0") == "":
            return "bad_shop"
        if not re.fullmatch(r"\d+", v):
            return {"shop": "bad_shop", "card": "bad_card", "id": "bad_id"}[ftype]
    elif ftype == "ifsc":
        if not re.fullmatch(r"[A-Z]{4}0[A-Z0-9]{6}", v):
            return "bad_ifsc"
    elif ftype == "date":
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
            return "bad_date"
    return None


def extract_field(ftype: str, text: str, today: date | None = None) -> dict:
    """Rule-based extraction. Returns {value, error}."""
    value = None
    if ftype == "name":
        value = _strip(text, _NAME_FILLERS_RE)
    elif ftype == "text":
        value = _strip(text, _TEXT_FILLERS_RE)
    elif ftype == "age":
        toks = [t for t in _tokens(text) if t not in ("saal", "sal", "years", "year", "old", "साल", "वर्ष", "సంవత్సరాలు", "ఏళ్ళు")]
        n = compose_number(toks)
        value = str(n) if n is not None else None
    elif ftype == "phone":
        d = digits_from_speech(text, loose=True)
        if len(d) == 12 and d.startswith("91"):
            d = d[2:]
        elif len(d) == 11 and d.startswith("0"):
            d = d[1:]
        value = d
    elif ftype in ("aadhaar", "account", "shop", "card", "id"):
        value = digits_from_speech(text, loose=True)
    elif ftype == "ifsc":
        value = parse_ifsc(text)
    elif ftype == "date":
        value = parse_date(text, today)
    return {"value": value, "error": validate(ftype, value)}
