
# คำเสริมสำหรับด่านแรก
EXTRA_FIRST_PASS_KEYWORDS = [
    "hack", "compromised", "exposed database", "credential leak",
    "dumped", "fullz", "initial access",

    # Thailand context
    ".th", "co.th", "go.th", "or.th", "thailand", "thai bank",
    "hacked", "hacker", "hacking", "defaced", "defacement",
    "leaked", "dump", "target", "user", "pass", "url",

    # Thai keywords
    "ข้อมูลรั่วไหล",
    "ข้อมูลหลุด",
    "ข้อมูลบัญชี",
    "รหัสผ่าน",
    "บัญชีผู้ใช้",
    "บัตรเครดิต",
    "ข้อมูลลูกค้า",
    "ฐานข้อมูลรั่วไหล",
    "เผยแพร่ข้อมูล",
    "ข้อมูลถูกขโมย",
]

CATEGORY_RULES = {
    "Payment Card Leak / Carding": [
        "cvv", "credit card", "card dump", "generated cards",
        "cc|mm|yy|cvv", "bin",
        "บัตรเครดิต", "ข้อมูลบัตร", "เลขบัตร"
    ],

    "Credential Leak": [
        "credential", "password", "combo list",
        "email:password", "password leak", "account leak",
        "รหัสผ่าน", "บัญชีผู้ใช้", "ข้อมูลบัญชี",
        "บัญชีรั่วไหล", "ข้อมูลเข้าสู่ระบบ"
    ],

    "Data Leak": [
        "data leak", "database leak", "data dump",
        "breach", "stolen data", "database exposed",
        "ข้อมูลรั่วไหล", "ข้อมูลหลุด", "ฐานข้อมูลรั่วไหล",
        "ข้อมูลลูกค้า", "ข้อมูลถูกขโมย", "เผยแพร่ข้อมูล"
    ],

    "Ransomware": [
        "ransomware", "victim", "leak site",
        "เรียกค่าไถ่", "มัลแวร์เรียกค่าไถ่"
    ],

    "CVE / Vulnerability": [
        "cve", "zero-day", "0day", "vulnerability", "exploit",
        "ช่องโหว่", "ช่องโหว่ระบบ", "การโจมตีช่องโหว่"
    ],

    "Malware": [
        "malware", "stealer", "rat", "loader", "backdoor",
        "มัลแวร์", "โปรแกรมอันตราย", "โทรจัน"
    ],

    "Phishing": [
        "phishing", "fake login", "phishing kit",
        "ฟิชชิง", "หลอกขโมยรหัสผ่าน", "เว็บไซต์ปลอม"
    ],
}

NEGATIVE_KEYWORDS = [
    "tutorial", "guide", "how to", "article",
    "research", "awareness", "webinar", "conference",
    "training", "course", "learn", "explained",
    "analysis", "giveaway", "promotion", "subscribe",
    "join our", "advertisement", "sponsor",

    # Thai negative keywords
    "บทความให้ความรู้",
    "คู่มือ",
    "อบรม",
    "สัมมนา",
    "วิธีป้องกัน",
    "การเรียนรู้",
    "เพื่อการศึกษา",
]

EVENT_RULES = {
    "Data Exposure": {
        "keywords": [
            "data leak", "database leak", "data dump",
            "leaked database", "stolen data",
            "customer data", "employee data", "database exposed",
            "ข้อมูลรั่วไหล", "ข้อมูลหลุด",
            "ฐานข้อมูลรั่วไหล", "ข้อมูลลูกค้า",
            "ข้อมูลถูกขโมย", "เผยแพร่ข้อมูล",
        ],
        "min_matches": 2,
    },

    "Credential Exposure": {
        "keywords": [
            "credential", "password", "combo list",
            "email:password", "password leak", "account leak",
            "รหัสผ่าน", "บัญชีผู้ใช้", "ข้อมูลบัญชี",
            "บัญชีรั่วไหล", "ข้อมูลเข้าสู่ระบบ",
        ],
        "min_matches": 2,
    },

    "Payment Card Exposure": {
        "keywords": [
            "cvv", "cvv2", "credit card", "card dump",
            "generated cards", "cc|mm|yy|cvv", "bin",
            "บัตรเครดิต", "ข้อมูลบัตร", "เลขบัตร",
        ],
        "min_matches": 2,
    },

    "Card Checker Activity": {
        "keywords": [
            "gateway", "approved", "declined",
            "card_declined", "otp_required",
            "shopify payments", "stripe", "bin", "BIN",
        ],
        "min_matches": 3,
    },

    "Underground Advertisement": {
        "keywords": [
            "shop dumps", "card shop", "marketplace",
            "dark web", "darknet", ".onion",
            "sell access", "rdp access",
            "shell access", "paid customers",
        ],
        "min_matches": 2,
    },

    "Ransomware Activity": {
        "keywords": [
            "ransomware", "victim", "leak site",
            "extortion", "decryptor",
            "เรียกค่าไถ่", "มัลแวร์เรียกค่าไถ่",
        ],
        "min_matches": 2,
    },
}

SEVERITY_MAP = {
    "Payment Card Exposure": "CRITICAL",
    "Credential Exposure": "CRITICAL",
    "Data Exposure": "HIGH",
    "Card Checker Activity": "HIGH",
    "Underground Advertisement": "MEDIUM",
    "Ransomware Activity": "CRITICAL",
    "CVE / Vulnerability": "MEDIUM",
    "Malware": "HIGH",
    "Phishing": "HIGH",
    "General Cyber Threat": "LOW",
}

# รวม Keyword จากทุกกฎให้ด่านแรก
# รู้จักคำที่ด่านสองใช้ตรวจสอบด้วย
KEYWORDS = sorted(set(
    EXTRA_FIRST_PASS_KEYWORDS
    + [kw for keywords in CATEGORY_RULES.values() for kw in keywords]
    + [kw for rule in EVENT_RULES.values() for kw in rule["keywords"]]
))
