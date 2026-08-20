from telethon import TelegramClient

from config import API_ID, API_HASH, TELEGRAM_SOURCES, MAX_ALERT_PER_CHECK
from keywords import KEYWORDS
from storage import save_users
from utils import (
    sanitize_sensitive_data,
    classify_category,
    classify_event,
    risk_score,
)

telethon_client = TelegramClient("cyber_news_session", API_ID, API_HASH)


async def check_telegram_sources(context, users):
    await telethon_client.start()

    for chat_id in users:
        sent_count = 0

        for source in TELEGRAM_SOURCES:
            if sent_count >= MAX_ALERT_PER_CHECK:
                break

            try:
                async for message in telethon_client.iter_messages(
                    source,
                    limit=20
                ):
                    if sent_count >= MAX_ALERT_PER_CHECK:
                        break

                    if not message.text:
                        continue

                    original_text = message.text
                    lower_text = original_text.lower()
                    post_id = f"telegram_{source}_{message.id}"

                    if post_id in users[chat_id]["sent_links"]:
                        continue

                    # ด่านแรก: ต้องมี keyword ที่เราสนใจก่อน
                    if not any(
                        keyword in lower_text
                        for keyword in KEYWORDS
                    ):
                        continue

                    # วิเคราะห์ Category และ Event
                    category, category_matches = classify_category(
                        original_text
                    )

                    event_result = classify_event(original_text)

                    event_type = event_result["event_type"]
                    event_matches = event_result["matches"]
                    score = event_result["score"]

                    # ถ้าเป็นเพียงการกล่าวถึงทั่วไป
                    # ให้ข้ามเพื่อลด False Positive
                    if event_type == "General Mention":
                        print(
                            f"Skip possible false positive "
                            f"({source} / message {message.id})"
                        )
                        continue

                    severity = risk_score(event_type)

                    safe_text = sanitize_sensitive_data(
                        original_text
                    )[:1000]

                    matched_text = (
                        ", ".join(event_matches)
                        if event_matches
                        else "-"
                    )

                    msg = (
                        f"🚨 Telegram Threat Alert [{severity}]\n\n"
                        f"Source: {source}\n"
                        f"Category: {category}\n"
                        f"Event Type: {event_type}\n"
                        f"Matched Indicators: {matched_text}\n"
                        f"Confidence Score: {score}\n\n"
                        f"Message Preview:\n{safe_text}\n\n"
                    )

                    await context.bot.send_message(
                        chat_id=int(chat_id),
                        text=msg
                    )

                    users[chat_id]["sent_links"].append(post_id)
                    save_users(users)
                    sent_count += 1

                    print(
                        f"ส่ง Telegram alert ให้ {chat_id} "
                        f"({sent_count}/{MAX_ALERT_PER_CHECK})"
                    )

            except Exception as e:
                print(
                    f"Telegram source error ({source}): {e}"
                )