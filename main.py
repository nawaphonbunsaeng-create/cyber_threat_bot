from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from config import BOT_TOKEN, CHECK_INTERVAL_SECONDS
from storage import load_users, save_users
from rss_reader import check_rss_news
from telegram_reader import check_telegram_sources, shutdown_telegram_client

users = load_users()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)

    if chat_id not in users:
        users[chat_id] = {"sent_links": []}
        save_users(users)

    await update.message.reply_text("✅ สมัครรับข่าว Cyber Security สำเร็จ")


async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)

    if chat_id in users:
        del users[chat_id]
        save_users(users)

    await update.message.reply_text("❌ ยกเลิกการรับข่าวแล้ว")


async def rss_job(context: ContextTypes.DEFAULT_TYPE):
    await check_rss_news(context, users)


async def telegram_job(context: ContextTypes.DEFAULT_TYPE):
    await check_telegram_sources(context, users)


app = (
    Application.builder()
    .token(BOT_TOKEN)
    .post_shutdown(shutdown_telegram_client)
    .build()
)

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("stop", stop))

# เช็ก RSS ทุก 5 นาที
#app.job_queue.run_repeating(
#    rss_job,
 #   interval=CHECK_INTERVAL_SECONDS,
  #  first=10,
#)

# เช็ก Telegram Group/Channel ทุก 5 นาที
app.job_queue.run_repeating(
    telegram_job,
    interval=CHECK_INTERVAL_SECONDS,
    first=20,
)

print("Bot Started...")
app.run_polling()
