import feedparser
from config import RSS_FEEDS, MAX_ALERT_PER_CHECK
from keywords import KEYWORDS
from storage import save_users


async def check_rss_news(context, users):
    for chat_id in users:
        sent_count = 0

        for rss in RSS_FEEDS:
            if sent_count >= MAX_ALERT_PER_CHECK:
                break

            feed = feedparser.parse(rss)

            for article in feed.entries:
                if sent_count >= MAX_ALERT_PER_CHECK:
                    break

                title = article.get("title", "")
                link = article.get("link", "")
                title_lower = title.lower()

                if not link or link in users[chat_id]["sent_links"]:
                    continue

                if any(keyword in title_lower for keyword in KEYWORDS):
                    msg = (
                        "🚨 Cyber Alert\n\n"
                        f"{title}\n\n"
                        f"{link}"
                    )

                    try:
                        await context.bot.send_message(chat_id=int(chat_id), text=msg)
                        users[chat_id]["sent_links"].append(link)
                        save_users(users)
                        sent_count += 1
                        print(f"ส่ง RSS alert ให้ {chat_id} ({sent_count}/{MAX_ALERT_PER_CHECK})")
                    except Exception as e:
                        print(f"RSS send error: {e}")
