import logging
import traceback
from discovery import get_free_games
from db import init_db, record_status
from notifier import send_discord_alert, send_error_alert
import sqlite3

DB_PATH = "claims.db"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("run.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

def has_status(offer_id: str, status: str) -> bool:
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT status FROM claimed_games WHERE offer_id = ?",
            (offer_id,),
        ).fetchone()
        return row is not None and row[0] == status

def main():
    init_db()
    logging.info("Starting Epic free games check...")

    results = get_free_games()
    active = results["active"]
    upcoming = results["upcoming"]
    logging.info(f"Found {len(active)} active and {len(upcoming)} upcoming free games.")

    # Notify active free games
    for game in active:
        if has_status(game["offer_id"], "CLAIMED"):
            logging.info(f"Skipping active (already sent): {game['title']}")
            continue

        if send_discord_alert(game):
            record_status(game["offer_id"], game["title"], game["url"], "CLAIMED")
            logging.info(f"Sent ACTIVE alert: {game['title']}")

    # Notify upcoming free games (once per game)
    for game in upcoming:
        if has_status(game["offer_id"], "UPCOMING_NOTIFIED") or has_status(game["offer_id"], "CLAIMED"):
            logging.info(f"Skipping upcoming (already sent): {game['title']}")
            continue

        if send_discord_alert(game):
            record_status(game["offer_id"], game["title"], game["url"], "UPCOMING_NOTIFIED")
            logging.info(f"Sent UPCOMING alert: {game['title']}")

    logging.info("Check complete.")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        err = traceback.format_exc()
        logging.error(f"Run failed:\n{err}")
        try:
            send_error_alert(err)
        except Exception as notify_err:
            logging.error(f"Failed to send error alert to Discord: {notify_err}")