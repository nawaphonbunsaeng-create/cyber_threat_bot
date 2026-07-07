# ===== Telegram Bot Token จาก BotFather =====
BOT_TOKEN = "8893167249:AAHtYQYfEHZGdo_2Vut2LWm-8vH0ZRQMvLM"

# ===== Telegram API สำหรับอ่าน Group/Channel ด้วย Telethon =====
API_ID = 12345678
API_HASH = " "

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

# ===== Telegram Group/Channel ที่ต้องการอ่าน =====
# ใส่ username ไม่ต้องมี @ เช่น "thehackernews"
# ต้องเป็นแหล่งที่บัญชี Telegram ของเราเข้าอ่านได้เท่านั้น
TELEGRAM_SOURCES = [
    " ",
]

USERS_FILE = " .json"
MAX_ALERT_PER_CHECK = 5
CHECK_INTERVAL_SECONDS = 300
