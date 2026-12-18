import requests

from config import DISCORD_WEBHOOK_URL


def send_discord_alert(hit):
    if not DISCORD_WEBHOOK_URL:
        print("Discord webhook is not configured.")
        return

    matched_text = ", ".join(hit["matches"]) if hit["matches"] else "-"

    embed = {
        "title": f"🚨 Telegram Threat Alert [{hit['severity']}]",
        "fields": [
            {
                "name": "Source",
                "value": str(hit["source"]),
                "inline": True,
            },
            {
                "name": "Category",
                "value": str(hit["category"]),
                "inline": True,
            },
            {
                "name": "Event Type",
                "value": str(hit["event_type"]),
                "inline": True,
            },
            {
                "name": "Matched Indicators",
                "value": matched_text[:1024],
                "inline": False,
            },
            {
                "name": "Confidence Score",
                "value": str(hit["score"]),
                "inline": True,
            },
            {
                "name": "Message Preview",
                "value": hit["safe_text"][:1024] or "-",
                "inline": False,
            },
        ],
    }

    payload = {
        "embeds": [embed]
    }

    try:
        response = requests.post(
            DISCORD_WEBHOOK_URL,
            json=payload,
            timeout=10,
        )

        response.raise_for_status()

        print(
            f"Discord alert sent: "
            f"{hit['source']} / {hit['event_type']}"
        )

    except requests.RequestException as e:
        print(f"Discord webhook error: {e}")