KEYWORDS = [
    # General cyber news
    "cve", "zero-day", "0day", "ransomware", "malware", "phishing", "hack",
    "compromised", "breach", "data leak", "data exposure", "stolen data",
    "database exposed", "exposed database", "credential leak",

    # Telegram threat / leak terms
    "credential", "combo list", "database leak", "data dump", "dumped",
    "cvv", "credit card", "card dump", "dumps", "bin", "fullz",
    "onion", "shop dumps", "generated cards", "cc|mm|yy|cvv","dark web", "darknet",
    "onion", ".onion", "sell access", "initial access", "rdp access", "shell access",

    # Organization / industry keywords example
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
