from datetime import datetime, timedelta, timezone
from discord_webhook import send_discord_alert
from telethon import TelegramClient

from config import (
    API_ID,
    API_HASH,
    TELEGRAM_SOURCES,
    MAX_ALERT_PER_CHECK,
    CHECK_INTERVAL_SECONDS,
)
from keywords import KEYWORDS
from storage import save_users
from utils import (
    sanitize_sensitive_data,
    classify_category,
    classify_event,
    risk_score,
    count_keyword_hits,
    normalize_text,
)

# ด่านแรกต้องเจอ keyword อย่างน้อยเท่านี้คำ กัน false positive
# จากคำกว้างคำเดียว (เช่นพูดถึง "bank" ลอยๆ ไม่เกี่ยวข้อมูลรั่ว)
MIN_FIRST_PASS_HITS = 2

# ข้อความเก่ากว่านี้ไม่ประมวลผล กันดึงข้อความเก่าซ้ำทุกรอบ
# คูณ 2 เผื่อ buffer กรณีรอบตรวจก่อนหน้าดีเลย์หรือพลาดไป
LOOKBACK = timedelta(seconds=CHECK_INTERVAL_SECONDS * 2)

# ข้อความที่ event_type เดียวกัน จาก source เดียวกัน ในรอบตรวจเดียวกัน
# เกินจำนวนนี้ ให้รวมเป็น digest 1 ข้อความแทนส่งทีละอัน (กัน spam จาก
# channel ประเภท card checker ที่โพสต์รูปแบบเดิมซ้ำถี่ๆ)
DIGEST_THRESHOLD = 3

telethon_client = TelegramClient("cyber_news_session", API_ID, API_HASH)


async def shutdown_telegram_client(_application):
    if telethon_client.is_connected():
        await telethon_client.disconnect()


def _collect_hits(source, messages, sent_links):
    """กรองเวลา + keyword + classify ข้อความจาก source เดียว คืน list ของ hit dict"""
    cutoff = datetime.now(timezone.utc) - LOOKBACK
    hits = []

    for message in messages:
        if not message.text:
            continue

        if message.date is not None and message.date < cutoff:
            continue

        original_text = message.text
        lower_text = normalize_text(original_text)
        post_id = f"telegram_{source}_{message.id}"

        if post_id in sent_links:
            continue

        # ด่านแรก: ต้องมี keyword ที่เราสนใจอย่างน้อย
        # MIN_FIRST_PASS_HITS คำ กันคำกว้างคำเดียวหลุดผ่าน
        if count_keyword_hits(KEYWORDS, lower_text) < MIN_FIRST_PASS_HITS:
            continue

        category, _ = classify_category(original_text)
        event_result = classify_event(original_text)
        event_type = event_result["event_type"]

        # ถ้าเป็นเพียงการกล่าวถึงทั่วไป ให้ข้ามเพื่อลด False Positive
        if event_type == "General Mention":
            print(
                f"Skip possible false positive "
                f"({source} / message {message.id})"
            )
            continue

        hits.append({
            "post_id": post_id,
            "source": source,
            "message_id": message.id,
            "category": category,
            "event_type": event_type,
            "matches": event_result["matches"],
            "score": event_result["score"],
            "severity": risk_score(event_type),
            "safe_text": sanitize_sensitive_data(original_text)[:1000],
        })

    return hits


def _group_for_digest(hits):
    """แยก hits เป็น (ส่งเดี่ยว, กลุ่มที่ต้องรวมเป็น digest)

    กลุ่มตาม (source, event_type) ถ้าจำนวนในกลุ่มเกิน DIGEST_THRESHOLD
    ถือว่าเป็น spam รูปแบบเดิมซ้ำถี่ (เช่น card checker) ให้รวมเป็น
    digest เดียวแทนส่งทีละอัน ที่เหลือส่งแบบเดิม
    """
    groups = {}
    for hit in hits:
        key = (hit["source"], hit["event_type"])
        groups.setdefault(key, []).append(hit)

    singles = []
    digests = []
    for group_hits in groups.values():
        if len(group_hits) > DIGEST_THRESHOLD:
            digests.append(group_hits)
        else:
            singles.extend(group_hits)

    return singles, digests


def _format_single(hit):
    matched_text = ", ".join(hit["matches"]) if hit["matches"] else "-"
    return (
        f"🚨 Telegram Threat Alert [{hit['severity']}]\n\n"
        f"Source: {hit['source']}\n"
        f"Category: {hit['category']}\n"
        f"Event Type: {hit['event_type']}\n"
        f"Matched Indicators: {matched_text}\n"
        f"Confidence Score: {hit['score']}\n\n"
        f"Message Preview:\n{hit['safe_text']}\n\n"
    )


def _format_digest(group_hits):
    source = group_hits[0]["source"]
    event_type = group_hits[0]["event_type"]
    severity = group_hits[0]["severity"]
    sample = group_hits[0]["safe_text"]

    return (
        f"🚨 Telegram Threat Alert [{severity}] (grouped)\n\n"
        f"Source: {source}\n"
        f"Event Type: {event_type}\n"
        f"Count: {len(group_hits)} messages in this check\n\n"
        f"Sample Preview:\n{sample}\n\n"
    )


async def check_telegram_sources(context, users):
    await telethon_client.start()

    for chat_id in users:
        all_hits = []

        for source in TELEGRAM_SOURCES:
            try:
                messages = [
                    m async for m in telethon_client.iter_messages(source, limit=20)
                ]
            except Exception as e:
                print(f"Telegram source error ({source}): {e}")
                continue

            all_hits.extend(
                _collect_hits(source, messages, users[chat_id]["sent_links"])
            )

        singles, digests = _group_for_digest(all_hits)

        sent_count = 0

        for hit in singles:
            if sent_count >= MAX_ALERT_PER_CHECK:
                break

            await context.bot.send_message(
                chat_id=int(chat_id),
                text=_format_single(hit),
            )

            send_discord_alert(hit)
            
            users[chat_id]["sent_links"].append(hit["post_id"])
            sent_count += 1

        for group_hits in digests:
            if sent_count >= MAX_ALERT_PER_CHECK:
                break

            await context.bot.send_message(
                chat_id=int(chat_id),
                text=_format_digest(group_hits),
            )
            for hit in group_hits:
                users[chat_id]["sent_links"].append(hit["post_id"])
            sent_count += 1

        if sent_count > 0:
            save_users(users)
            print(
                f"ส่ง Telegram alert ให้ {chat_id} "
                f"({sent_count} ข้อความ, รวม {len(all_hits)} hits)"
            )