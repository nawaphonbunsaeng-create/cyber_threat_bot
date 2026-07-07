import re
from keywords import CATEGORY_RULES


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


def classify_category(text: str) -> str:
    lower_text = text.lower()
    for category, words in CATEGORY_RULES.items():
        if any(word in lower_text for word in words):
            return category
    return "Cyber Security News"


def risk_score(category: str) -> str:
    if category in ["Payment Card Leak / Carding", "Credential Leak", "Ransomware"]:
        return "HIGH"
    if category in ["Data Leak", "Malware", "CVE / Vulnerability", "Phishing"]:
        return "MEDIUM"
    return "LOW"
