# Cyber Threat Telegram Bot Refactor (v0.0.2)

## วิธีรัน

1. ติดตั้ง library
```bash
pip install -r requirements.txt
```

2. กรอกค่าในไฟล์ `.env`
- ใส่ `BOT_TOKEN`
- ใส่ `API_ID`
- ใส่ `API_HASH`
- ใส่ชื่อ channel/group ใน `TELEGRAM_SOURCES`

3. รัน
```bash
python main.py
```

4. ครั้งแรก Telethon จะถามเบอร์ Telegram และ OTP
หลังจาก login สำเร็จ จะมีไฟล์ `cyber_news_session.session` ถูกสร้างไว้

5. ส่ง `/start` ไปหาบอท เพื่อสมัครรับข่าว

## Flow

RSS Feed -> rss_reader.py -> Bot Alert
Telegram Group/Channel -> telegram_reader.py -> sanitize -> classify -> Bot Alert
