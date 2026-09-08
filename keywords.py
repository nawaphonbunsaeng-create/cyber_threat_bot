# คำเสริมที่ไม่ได้อยู่ใน CATEGORY_RULES/EVENT_RULES แต่ต้องการให้ด่านแรกรู้จัก
EXTRA_FIRST_PASS_KEYWORDS = [
    "hack", "compromised", "exposed database", "credential leak",
    "dumped", "fullz", "initial access",

    # Thailand context
    ".th", "co.th", "go.th", "or.th", "thailand", "thai bank",
]

CATEGORY_RULES = {
    "Payment Card Leak / Carding": [
        "cvv", "credit card", "card dump", "generated cards", "cc|mm|yy|cvv", "bin"
    ],
    "Credential Leak": [
        "credential", "combo list", "email:password", "password leak", "account leak"
    ],
    "Data Leak": [
        "data leak", "database leak", "data dump", "breach", "stolen data", "database exposed"
    ],
    "Ransomware": [
        "ransomware", "victim", "leak site"
    ],
    "CVE / Vulnerability": [
        "cve", "zero-day", "0day", "vulnerability", "exploit"
    ],
    "Malware": [
        "malware", "stealer", "rat", "loader", "backdoor"
    ],
    "Phishing": [
        "phishing", "fake login", "phishing kit"
    ],
}

NEGATIVE_KEYWORDS = [
    "tutorial",
    "guide",
    "how to",
    "article",
    "research",
    "awareness",
    "webinar",
    "conference",
    "training",
    "course",
    "learn",
    "explained",
    "analysis",
    "giveaway",
    "promotion",
    "subscribe",
    "join our",
    "advertisement",
    "sponsor",
]


EVENT_RULES = {
    "Data Exposure": {
        "keywords": [
            "data leak",
            "database leak",
            "data dump",
            "leaked database",
            "stolen data",
            "customer data",
            "employee data",
            "database exposed",
        ],
        "min_matches": 2,
    },

    "Credential Exposure": {
        "keywords": [
            "credential",
            "combo list",
            "email:password",
            "password leak",
            "account leak",
        ],
        "min_matches": 2,
    },

    "Payment Card Exposure": {
        "keywords": [
            "cvv",
            "cvv2",
            "credit card",
            "card dump",
            "generated cards",
            "cc|mm|yy|cvv",
            "bin",
            "BIN",
        ],
        "min_matches": 2,
    },

    "Card Checker Activity": {
        "keywords": [
            "gateway",
            "approved",
            "declined",
            "card_declined",
            "otp_required",
            "shopify payments",
            "stripe",
            "bin",
            "BIN",
        ],
        "min_matches": 3,
    },

    "Underground Advertisement": {
        "keywords": [
            "shop dumps",
            "card shop",
            "marketplace",
            "dark web",
            "darknet",
            ".onion",
            "sell access",
            "rdp access",
            "shell access",
            "paid customers",
        ],
        "min_matches": 2,
    },

    "Ransomware Activity": {
        "keywords": [
            "ransomware",
            "victim",
            "leak site",
            "extortion",
            "decryptor",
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


# ด่านแรก (first-pass) ต้องรู้จักทุกคำที่ด่านสอง (CATEGORY_RULES/EVENT_RULES)
# ใช้จริง ไม่งั้นข้อความจะไม่มีทางผ่านด่านแรกไปถึงด่านสองได้เลย
# ประกอบจากแหล่งเดียวกันเสมอ กันหลุด sync ระหว่าง 2 ด่าน
KEYWORDS = sorted(set(
    EXTRA_FIRST_PASS_KEYWORDS
    + [kw for keywords in CATEGORY_RULES.values() for kw in keywords]
    + [kw for rule in EVENT_RULES.values() for kw in rule["keywords"]]
))