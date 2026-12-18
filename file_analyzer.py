
from file_extractor import extract_text

from utils import (
    normalize_text,
    count_keyword_hits,
    classify_category,
    classify_event,
    risk_score,
    sanitize_sensitive_data,
)

from keywords import KEYWORDS

MIN_FIRST_PASS_HITS = 2


def analyze_file(file_path):
    """ดึงข้อความจากไฟล์และวิเคราะห์ภัยคุกคาม"""

    # 1. ดึงข้อความจากไฟล์
    try:
        original_text = extract_text(file_path)
    except (ValueError, FileNotFoundError) as e:
        return {
            "status": "error",
            "message": str(e),
        }

    if not original_text.strip():
        return {
            "status": "empty",
            "message": "ไม่พบข้อความในไฟล์",
        }

    # 2. ปกปิดข้อมูลสำคัญก่อนนำไปแสดงผล
    safe_text = sanitize_sensitive_data(original_text)[:1000]

    # 3. ปรับรูปแบบข้อความ
    lower_text = normalize_text(original_text)

    # 4. ตรวจสอบ Keyword อย่างน้อย 2 คำ
    keyword_hits = count_keyword_hits(KEYWORDS, lower_text)

    if keyword_hits < MIN_FIRST_PASS_HITS:
        return {
            "status": "not_detected",
            "keyword_hits": keyword_hits,
            "safe_text": safe_text,
            "message": "ไม่พบ Keyword ตามเกณฑ์ที่กำหนด",
        }

    # 5. จำแนกหมวดหมู่
    category, category_matches = classify_category(original_text)

    # 6. จำแนกประเภทเหตุการณ์
    event_result = classify_event(original_text)
    event_type = event_result["event_type"]

    if event_type == "General Mention":
        return {
            "status": "general_mention",
            "keyword_hits": keyword_hits,
            "safe_text": safe_text,
            "message": "เป็นการกล่าวถึงทั่วไป",
        }

    # 7. ตรวจสอบ Negative Keywords
    if (
        event_result["negative_matches"]
        and event_result["score"] <= 0
    ):
        return {
            "status": "needs_review",
            "keyword_hits": keyword_hits,
            "category": category,
            "event_type": event_type,
            "matches": event_result["matches"],
            "negative_matches": event_result["negative_matches"],
            "score": event_result["score"],
            "safe_text": safe_text,
            "message": "พบคำที่อาจบ่งชี้ว่าเป็นเนื้อหาให้ความรู้ ควรตรวจสอบเพิ่มเติม",
        }

    # 8. ประเมินความเสี่ยง
    return {
        "status": "detected",
        "keyword_hits": keyword_hits,
        "category": category,
        "category_matches": category_matches,
        "event_type": event_type,
        "matches": event_result["matches"],
        "negative_matches": event_result["negative_matches"],
        "score": event_result["score"],
        "severity": risk_score(event_type),
        "safe_text": safe_text,
    }
