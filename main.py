
import os
import tempfile
import certifi

from telegram import Update
from telegram.request import HTTPXRequest
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from config import BOT_TOKEN
from storage import load_users, save_users
from file_analyzer import analyze_file


if not BOT_TOKEN:
    raise RuntimeError("ไม่พบ BOT_TOKEN ในไฟล์ .env")


users = load_users()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat is None or update.message is None:
        return

    if update.effective_chat.type != "private":
        return

    chat_id = str(update.effective_chat.id)

    if chat_id not in users:
        users[chat_id] = {"sent_links": []}
        save_users(users)

    await update.message.reply_text(
        "✅ ยินดีต้อนรับสู่ Cyber Threat File Test Bot\n\n"
        "คุณสามารถส่งไฟล์ PDF, DOCX หรือ TXT "
        "เพื่อให้บอทวิเคราะห์ข้อความที่อาจเกี่ยวข้องกับภัยไซเบอร์ได้"
    )


async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat is None or update.message is None:
        return

    if update.effective_chat.type != "private":
        return

    chat_id = str(update.effective_chat.id)

    if chat_id in users:
        del users[chat_id]
        save_users(users)

    await update.message.reply_text("❌ ยกเลิกการใช้งานแล้ว")


async def handle_document(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if update.message is None or update.message.document is None:
        return

    if update.effective_chat is None:
        return

    if update.effective_chat.type != "private":
        await update.message.reply_text(
            "กรุณาส่งไฟล์ผ่านแชทส่วนตัวกับบอท"
        )
        return

    document = update.message.document
    file_name = document.file_name or ""
    extension = os.path.splitext(file_name)[1].lower()

    if extension not in [".pdf", ".docx", ".txt"]:
        await update.message.reply_text(
            "❌ รองรับเฉพาะไฟล์ PDF, DOCX และ TXT"
        )
        return

    max_size = 10 * 1024 * 1024

    if document.file_size is not None and document.file_size > max_size:
        await update.message.reply_text(
            "❌ ไฟล์มีขนาดใหญ่เกินไป (จำกัด 10 MB)"
        )
        return

    file_path = None

    try:
        await update.message.reply_text(
            "⏳ กำลังดาวน์โหลดและวิเคราะห์ไฟล์ กรุณารอสักครู่..."
        )

        with tempfile.NamedTemporaryFile(
            suffix=extension,
            delete=False
        ) as temp_file:
            file_path = temp_file.name

        telegram_file = await document.get_file()
        await telegram_file.download_to_drive(
            custom_path=file_path
        )

        if os.path.getsize(file_path) > max_size:
            await update.message.reply_text(
                "❌ ไฟล์มีขนาดใหญ่เกินไป (จำกัด 10 MB)"
            )
            return

        result = analyze_file(file_path)
        status = result["status"]

        if status == "detected":
            message = (
                "⚠️ ตรวจพบข้อมูลที่อาจเกี่ยวข้องกับภัยไซเบอร์\n\n"
                f"หมวดหมู่: {result['category']}\n"
                f"เหตุการณ์: {result['event_type']}\n"
                f"ระดับความเสี่ยง: {result['severity']}\n"
                f"Keyword ที่พบ: {result['keyword_hits']} คำ"
            )

        elif status == "needs_review":
            message = (
                "🔎 พบข้อความที่ควรตรวจสอบเพิ่มเติม\n\n"
                f"หมวดหมู่: {result['category']}\n"
                f"เหตุการณ์: {result['event_type']}\n"
                f"รายละเอียด: {result['message']}"
            )

        elif status == "error":
            message = f"❌ {result['message']}"

        else:
            message = result.get(
                "message",
                "ไม่พบข้อมูลที่ต้องแจ้งเตือน"
            )

        await update.message.reply_text(message)

    except Exception as e:
        print(f"File processing error: {type(e).__name__}: {e}")

        await update.message.reply_text(
            "❌ เกิดข้อผิดพลาดระหว่างประมวลผลไฟล์ "
            "กรุณาตรวจสอบไฟล์อีกครั้ง"
        )

    finally:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)


# ตั้งค่าการเชื่อมต่อ Telegram API
request = HTTPXRequest(
    connection_pool_size=8,
    read_timeout=30,
    write_timeout=30,
    connect_timeout=30,
    pool_timeout=10,
    httpx_kwargs={"verify": certifi.where()}
)

# ตั้งค่าสำหรับการรับข้อความและอัปเดตจาก Telegram
get_updates_request = HTTPXRequest(
    connection_pool_size=8,
    read_timeout=30,
    write_timeout=30,
    connect_timeout=30,
    pool_timeout=10,
    http_version="1.1",
    httpx_kwargs={"verify": certifi.where()}
)


# สร้าง Telegram Bot Application
app = (
    Application.builder()
    .token(BOT_TOKEN)
    .request(request)
    .get_updates_request(get_updates_request)
    .build()
)


# ลงทะเบียนคำสั่งและตัวรับไฟล์
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("stop", stop))
app.add_handler(
    MessageHandler(filters.Document.ALL, handle_document)
)


if __name__ == "__main__":
    print("File Extraction Test Bot Started...")
    app.run_polling()
