import re
import unicodedata
from keywords import (
    CATEGORY_RULES,
    EVENT_RULES,
    NEGATIVE_KEYWORDS,
    SEVERITY_MAP,
)

# คำสั้น (<=4 ตัวอักษร ไม่มีวรรค) ตรวจแบบ substring ธรรมดาจะชนคำอื่นง่าย
# (เช่น "bin" ไปแมตช์ใน "combine") ต้องบังคับ word boundary
_WORD_BOUNDARY_MAX_LEN = 4

# ตัวอักษรหน้าตาคล้ายละติน แต่เป็นคนละ codepoint (ซีริลลิก/กรีก ที่มักใช้
# หลบ keyword filter เช่น "с" ซีริลลิกแทน "c" ละติน) แมปกลับเป็นละตินปกติ
_HOMOGLYPH_MAP = str.maketrans({
    "а": "a", "А": "A",  # cyrillic a
    "с": "c", "С": "C",  # cyrillic es
    "е": "e", "Е": "E",  # cyrillic ie
    "о": "o", "О": "O",  # cyrillic o
    "р": "p", "Р": "P",  # cyrillic er
    "х": "x", "Х": "X",  # cyrillic ha
    "у": "y",            # cyrillic u
    "і": "i", "І": "I",  # cyrillic/ukrainian i
    "ѕ": "s",            # cyrillic dze
    "ⅼ": "l",            # roman numeral small l
})

# ตัวคั่นที่มักแทรกระหว่างตัวอักษรเพื่อหลบ keyword filter (c.v.v, c_v_v,
# c-v-v ฯลฯ) ตัดทิ้งทั้งหมดเพื่อเทียบแบบ "ตัวอักษรติดกัน" กับ keyword
# ที่ตัดช่องว่างออกเหมือนกัน (ตั้งใจไม่รวม \s ปกติ กันคำคนละคำถูกเชื่อมมั่ว
# เช่น "the bin is here" ไม่ควรกลายเป็น "thebinishere")
_SEPARATOR_RE = re.compile(r"[._\-|/*+~]+")


def normalize_text(text: str) -> str:
    """ทำ text ให้เทียบ keyword ได้แม่นขึ้น กันหลบด้วย unicode/ตัวคั่นแทรก

    - NFKD: ตัวอักษร styled/full-width (𝗰𝘃𝘃, ｃｖｖ) กลับเป็นรูปมาตรฐาน
    - ตัด combining mark (สระ/วรรณยุกต์ประกอบ, accent แปลกปน)
    - แมป homoglyph (ซีริลลิก/กรีกหน้าตาคล้ายละติน) กลับเป็นละติน
    - ไม่ยุบตัวคั่นตรงนี้ เพราะ keyword ที่มีวรรคเว้น (เช่น "credit card")
      ยังต้องพึ่งช่องว่างจริงในการแมตช์
    """
    if not text:
        return ""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.translate(_HOMOGLYPH_MAP)
    return text.lower()


# คำสั้นกว่านี้ (ตัวอักษรล้วน ไม่รวม boundary) ไม่ใช้ separator-fallback
# เพราะเสี่ยง false positive สูง — คำสั้นเป็น substring ของคำอื่นที่บังเอิญ
# มีตัวคั่นเองได้ง่าย (เช่น "bin" ไปแมตช์ "com-bi-ne" หลัง join ตัวคั่นทิ้ง)
# ยาวตั้งแต่ 5 ตัวอักษรขึ้นไปถึงจะเปิด fallback นี้ให้
_SEPARATOR_FALLBACK_MIN_LEN = 5


def _keyword_in_text(keyword: str, lower_text: str) -> bool:
    kw = keyword.lower()

    if len(kw) <= _WORD_BOUNDARY_MAX_LEN and " " not in kw:
        return re.search(rf"\b{re.escape(kw)}\b", lower_text) is not None

    if kw in lower_text:
        return True

    # คำสั้น (ผ่านเงื่อนไขบนไปแล้วแต่ไม่แมตช์) ไม่เปิด fallback ต่อ
    if len(re.sub(r"\s", "", kw)) < _SEPARATOR_FALLBACK_MIN_LEN:
        return False

    if not _SEPARATOR_RE.search(lower_text):
        return False

    # fallback กันตัวคั่นแทรกระหว่างตัวอักษร (c-r-e-d-i-t, c_a_r_d) สำหรับ
    # keyword ยาวพอที่ความเสี่ยง false positive ต่ำ: ตัดตัวคั่นทิ้งทั้ง
    # ข้อความและ keyword แล้วเทียบแบบ substring ตรงๆ (ไม่ใช้ \b เพราะ
    # ข้อความหลัง join ไม่มี boundary ระหว่างคำเดิมแล้ว)
    joined_text = _SEPARATOR_RE.sub("", lower_text)
    joined_kw = _SEPARATOR_RE.sub("", kw)
    return joined_kw in joined_text


def sanitize_sensitive_data(text: str) -> str:
    """ซ่อนข้อมูลอ่อนไหวก่อนส่งเข้าแชท SOC"""
    if not text:
        return ""

    # ซ่อนรูปแบบ CC|MM|YY|CVV ก่อน เพราะละเอียดกว่าเลขบัตรเดี่ยว
    text = re.sub(
        r"\b\d{13,19}\|\d{1,2}\|\d{2,4}\|\d{3,4}\b",
        "[REDACTED_PAYMENT_CARD]",
        text,
    )

    # ซ่อนเลขบัตร 13-19 หลัก
    text = re.sub(r"\b\d{13,19}\b", "[REDACTED_CARD]", text)

    # ซ่อน email:password แบบง่าย
    text = re.sub(
        r"[\w\.-]+@[\w\.-]+\.\w+:\S+",
        "[REDACTED_CREDENTIAL]",
        text,
    )

    return text

def count_keyword_hits(keywords, lower_text: str) -> int:
    return sum(1 for keyword in keywords if _keyword_in_text(keyword, lower_text))


def classify_category(text: str):
    lower_text = normalize_text(text)

    best_category = "General Cyber Threat"
    best_matches = []

    for category, keywords in CATEGORY_RULES.items():
        matches = [
            keyword
            for keyword in keywords
            if _keyword_in_text(keyword, lower_text)
        ]

        if len(matches) > len(best_matches):
            best_category = category
            best_matches = matches

    return best_category, best_matches


def classify_event(text: str):
    lower_text = normalize_text(text)

    best_event = "General Mention"
    best_matches = []
    best_score = None

    # ลดคะแนนข้อความที่ดูเป็นบทความ/สื่อความรู้
    negative_matches = [
        keyword
        for keyword in NEGATIVE_KEYWORDS
        if _keyword_in_text(keyword, lower_text)
    ]

    negative_penalty = len(negative_matches)

    for event_name, rule in EVENT_RULES.items():
        matches = [
            keyword
            for keyword in rule["keywords"]
            if _keyword_in_text(keyword, lower_text)
        ]

        if len(matches) < rule["min_matches"]:
            continue

        score = len(matches) - negative_penalty

        if best_score is None or score > best_score:
            best_event = event_name
            best_matches = matches
            best_score = score

    return {
        "event_type": best_event,
        "matches": best_matches,
        "negative_matches": negative_matches,
        "score": best_score if best_score is not None else 0,
    }


def risk_score(event_type: str) -> str:
    return SEVERITY_MAP.get(event_type, "LOW")
