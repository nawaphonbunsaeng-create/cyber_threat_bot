# Cyber Threat Telegram Bot (v0.0.2)

บอท Telegram แจ้งเตือนภัยไซเบอร์ เน้นข้อมูลรั่ว (data leak) ในไทย — เช่น ข้อมูลบัตรเครดิตหลุด, credential/user-pass หลุด — และเสริมด้วยภัยไซเบอร์ทั่วไป (โดเมนไทยและต่างประเทศ) โดยดักฟังข้อความจาก Telegram group/channel ที่กำหนดไว้ แล้วส่ง alert เข้าแชทส่วนตัวของผู้สมัคร

## Flow การทำงาน

```
Telegram Group/Channel
        ↓ (Telethon อ่านข้อความ)
   กรองข้อความเก่า (เก็บเฉพาะช่วงเวลาล่าสุด)
        ↓
   sanitize ข้อมูลอ่อนไหว (redact เลขบัตร/credential)
        ↓
   ตรวจ keyword ด่านแรก (ต้องเจอ ≥2 คำ กัน false positive)
        ↓
   classify category + event type (ด่านสอง ตรวจเงื่อนไขละเอียด)
        ↓
   จัดกลุ่มข้อความรูปแบบเดิมที่ถี่เกิน → รวมเป็น digest เดียว
        ↓
   ส่ง alert เข้า Telegram หาผู้สมัคร (/start)
```

RSS feed reader ([rss_reader.py](rss_reader.py)) มีอยู่ในโค้ดแต่**ปิดใช้งานแล้ว** (comment out ใน [main.py](main.py)) — เดิมออกแบบไว้ดึงข่าวจาก RSS แหล่งข่าวความปลอดภัยสากล แต่ตัดออกเพื่อโฟกัสที่ข้อมูลรั่วไทยจาก Telegram แทน

## โครงสร้างไฟล์

| ไฟล์ | หน้าที่ |
|------|---------|
| [main.py](main.py) | Entry point — สร้าง bot, ผูก command handler, ตั้ง schedule ตรวจ Telegram ทุก `CHECK_INTERVAL_SECONDS` |
| [telegram_reader.py](telegram_reader.py) | อ่านข้อความจาก Telegram source ด้วย Telethon, กรองเวลา/keyword, จัดกลุ่ม digest, ส่ง alert |
| [keywords.py](keywords.py) | นิยาม keyword, category rule, event rule, severity mapping — `KEYWORDS` (ด่านแรก) generate อัตโนมัติจาก `CATEGORY_RULES`+`EVENT_RULES` เพื่อไม่ให้ 2 ด่านหลุด sync กัน |
| [utils.py](utils.py) | logic ตรวจจับ — `normalize_text()` (unicode/homoglyph normalize กันข้อความหลบ keyword), `classify_category()`, `classify_event()`, `sanitize_sensitive_data()` (redact เลขบัตร/credential ก่อนแสดงผล) |
| [storage.py](storage.py) | โหลด/บันทึกรายชื่อผู้สมัคร + ลิงก์ที่เคยส่งแล้ว (`users.json`) |
| [rss_reader.py](rss_reader.py) | RSS feed reader — ปัจจุบันปิดใช้งาน |
| [config.py](config.py) | โหลดค่าตั้งต้นจาก `.env` |
| [copy_config.py](copy_config.py) | Template ตัวอย่างสำหรับตั้งค่าแบบเก่า (ก่อนย้ายมาใช้ `.env`) |

## วิธีติดตั้งและรัน

### 1. ติดตั้ง dependency

```bash
pip install -r requirements.txt
```

### 2. ตั้งค่า `.env`

สร้างไฟล์ `.env` ที่ root โปรเจกต์:

```env
# Telegram Bot Token จาก BotFather
BOT_TOKEN=

# Telegram API credentials จาก https://my.telegram.org
API_ID=
API_HASH=

# ชื่อ channel/group ที่ต้องการอ่าน (ไม่ต้องมี @, คั่นด้วย comma)
TELEGRAM_SOURCES=

# ค่าตั้งต้นอื่นๆ
USERS_FILE=users.json
MAX_ALERT_PER_CHECK=5
CHECK_INTERVAL_SECONDS=300
```

**หาค่าแต่ละตัวได้ที่ไหน:**
- `BOT_TOKEN` — เปิด Telegram หา `@BotFather` ส่ง `/newbot` ตั้งชื่อ+username แล้วรับ token
- `API_ID` / `API_HASH` — เข้า [my.telegram.org](https://my.telegram.org) ล็อกอินด้วยเบอร์ Telegram → API development tools → สร้าง app (short name ห้ามมี `_` หรืออักขระพิเศษ)
- `TELEGRAM_SOURCES` — username ของ group/channel ที่ account Telegram ของคุณเข้าถึงได้ (ต้อง join ไว้ก่อน ไม่งั้น Telethon จะ error "Cannot find any entity")

### 3. รันบอท

```bash
python main.py
```

ครั้งแรกจะถามเบอร์ Telegram และ OTP เพื่อ login ผ่าน Telethon หลัง login สำเร็จจะสร้างไฟล์ `cyber_news_session.session` เก็บ session ไว้ (รันครั้งถัดไปไม่ต้อง login ซ้ำ)

**ห้ามรันซ้อนกันหลาย instance พร้อมกัน** — Telegram bot API อนุญาตแค่ 1 connection ต่อ token เท่านั้น รันซ้อนจะเจอ `telegram.error.Conflict`

### 4. สมัครรับ alert

ส่ง `/start` ไปหาบอทใน Telegram เพื่อสมัครรับข่าว ส่ง `/stop` เพื่อยกเลิก

## กลไกลดข้อความ noise

โปรเจกต์นี้ผ่านการปรับแก้เพื่อลด false positive และ spam จากช่องทาง Telegram ที่มีข้อความหลากหลายรูปแบบมาก:

- **กรองเวลา** — ประมวลผลเฉพาะข้อความที่โพสต์ในช่วง `CHECK_INTERVAL_SECONDS × 2` ล่าสุด กันดึงข้อความเก่าซ้ำทุกรอบตรวจ
- **ด่านแรกต้อง ≥2 keyword** — กันคำกว้างคำเดียว (เช่น "bank" ลอยๆ) หลุดผ่านง่ายเกินไป
- **Word boundary matching** — คำสั้น (`bin`, `cve`) ตรวจแบบ whole-word กัน false positive จาก substring (เช่น "combine" ไม่ควรนับเป็น "bin")
- **Unicode normalize** — แปลงตัวอักษร styled/full-width (𝗰𝘃𝘃) และ homoglyph (ซีริลลิกที่หน้าตาเหมือนละติน) กลับเป็นรูปมาตรฐานก่อนตรวจ เพื่อจับข้อความที่พยายามหลบ keyword filter
- **Digest grouping** — ข้อความรูปแบบเดิมจาก source เดียวกัน (event type เดียวกัน) ที่โผล่ถี่เกิน threshold ในรอบตรวจเดียว (เช่น card-checker bot spam) จะถูกรวมเป็น alert สรุปเดียวแทนส่งทีละข้อความ

## ปัญหาที่รู้อยู่ / กำลังพัฒนาต่อ

- **Keyword ยังต้องปรับเรื่อยๆ** — ข้อความใน channel ใต้ดินไม่มีรูปแบบตายตัว ต้องรวบรวมคำเพิ่มตามที่พบจริง
- **Confidence score** — ตัวเลขคะแนนใน alert ยังไม่มีที่มาอ้างอิงชัดเจน (นับจำนวน keyword ที่ตรงลบด้วย negative keyword) กำลังพิจารณาปรับหรือตัดออก
- **ยังส่ง alert ได้แค่ผ่าน Telegram** — เป้าหมายถัดไปคือให้แสดงผล alert ที่อื่นได้โดยไม่ต้องเปิด Telegram (เช่น เว็บ dashboard)
