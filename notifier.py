import os
import requests
from dotenv import load_dotenv

load_dotenv()

WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")

def _post(payload: dict) -> bool:
    if not WEBHOOK_URL:
        print("Missing DISCORD_WEBHOOK_URL in .env")
        return False
    resp = requests.post(WEBHOOK_URL, json=payload, timeout=15)
    resp.raise_for_status()
    return True

def send_discord_alert(game: dict) -> bool:
    if game.get("kind") == "UPCOMING":
        embed = {
            "title": f"⏳ Coming Soon (Free): {game['title']}",
            "url": game["url"],
            "description": f"Goes free on **{game['starts_at'][:10]}** (ends {game['ends_at'][:10]}).",
            "color": 0xF5A623,  # Amber
        }
        content = "@everyone New upcoming free game announced!"
    else:
        embed = {
            "title": f"🎮 Free Now: {game['title']}",
            "url": game["url"],
            "description": f"Claim it before **{game['ends_at'][:10]}**!",
            "color": 0x0078F2,  # Epic blue
        }
        content = "@everyone New free game is live!"

    if game.get("image_url"):
        embed["image"] = {"url": game["image_url"]}

    payload = {
        "username": "Epic Freebies",
        "content": content,
        "allowed_mentions": {"parse": ["everyone"]},
        "embeds": [embed],
    }

    return _post(payload)

def send_error_alert(message: str) -> bool:
    embed = {
        "title": "⚠️ Epic Scout Error",
        "description": f"```\n{message[:1800]}\n```",
        "color": 0xE74C3C,  # Red
    }
    return _post({"username": "Epic Freebies", "embeds": [embed]})