KEYWORDS = [
    # General cyber news
    "cve", "zero-day", "0day", "ransomware", "malware", "phishing", "hack",
    "compromised", "breach", "data leak", "data exposure", "stolen data",
    "database exposed", "exposed database", "credential leak",

    # Telegram threat / leak terms
    "credential", "combo list", "database leak", "data dump", "dumped",
    "cvv", "credit card", "card dump", "dumps", "bin", "fullz", "BIN",
    "onion", "shop dumps", "generated cards", "cc|mm|yy|cvv","dark web", "darknet",
    "onion", ".onion", "sell access", "initial access", "rdp access", "shell access", "target",

    # Organization / industry keywords
    "bank", "bank thailand",
]

CATEGORY_RULES = {
    "Payment Card Leak / Carding": [
        "cvv", "credit card", "card dump", "dumps", "generated cards", "cc|mm|yy|cvv", "bin"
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
            "contact",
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