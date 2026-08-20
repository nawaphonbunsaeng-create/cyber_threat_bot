import re
from keywords import (
    CATEGORY_RULES,
    EVENT_RULES,
    NEGATIVE_KEYWORDS,
    SEVERITY_MAP,
)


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

def classify_category(text: str):
    lower_text = text.lower()

    best_category = "General Cyber Threat"
    best_matches = []

    for category, keywords in CATEGORY_RULES.items():
        matches = [
            keyword
            for keyword in keywords
            if keyword.lower() in lower_text
        ]

        if len(matches) > len(best_matches):
            best_category = category
            best_matches = matches

    return best_category, best_matches


def classify_event(text: str):
    lower_text = text.lower()

    best_event = "General Mention"
    best_matches = []
    best_score = 0

    # ลดคะแนนข้อความที่ดูเป็นบทความ/สื่อความรู้
    negative_matches = [
        keyword
        for keyword in NEGATIVE_KEYWORDS
        if keyword in lower_text
    ]

    negative_penalty = len(negative_matches)

    for event_name, rule in EVENT_RULES.items():
        matches = [
            keyword
            for keyword in rule["keywords"]
            if keyword in lower_text
        ]

        score = len(matches) - negative_penalty

        if (
            len(matches) >= rule["min_matches"]
            and score > best_score
        ):
            best_event = event_name
            best_matches = matches
            best_score = score

    return {
        "event_type": best_event,
        "matches": best_matches,
        "negative_matches": negative_matches,
        "score": best_score,
    }


def risk_score(event_type: str) -> str:
    return SEVERITY_MAP.get(event_type, "LOW")
