
import os
from dotenv import load_dotenv

load_dotenv()

# ===== Telegram Test Bot =====
BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("ไม่พบ BOT_TOKEN ในไฟล์ .env")

# ===== Telegram API / Telethon =====
# ยังไม่เปิดใช้งานในระบบทดสอบ File Extraction
API_ID = None
API_HASH = None

# ===== Discord =====
# ปิดการส่งแจ้งเตือน Discord ในระบบทดสอบ
DISCORD_WEBHOOK_URL = ""

# ===== RSS Sources =====
RSS_FEEDS = [
    "https://feeds.feedburner.com/TheHackersNews",
    "https://www.bleepingcomputer.com/feed/",
    "https://krebsonsecurity.com/feed/",
    "https://www.darkreading.com/rss.xml",
    "https://www.securityweek.com/feed/",
    "https://securelist.com/feed/",
    "https://isc.sans.edu/rssfeed_full.xml",
    "https://news.sophos.com/en-us/category/security-operations/feed/",
    "https://nvd.nist.gov/feeds/xml/cve/misc/nvd-rss.xml",
    "https://www.cisa.gov/cybersecurity-advisories/all.xml",
]

# ===== Telegram Sources =====
# ไม่อ่าน Group/Channel เดิมในช่วงทดสอบ
TELEGRAM_SOURCES = []

# ===== Storage =====
# แยกไฟล์ผู้ใช้ออกจากระบบเดิม
USERS_FILE = "test_users.json"

# ===== System Settings =====
MAX_ALERT_PER_CHECK = 5
CHECK_INTERVAL_SECONDS = 300
