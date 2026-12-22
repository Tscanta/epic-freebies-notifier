# Epic Freebies Notifier

A lightweight Python script that checks the Epic Games Store for **active** and **upcoming** free games, deduplicates them with SQLite, and sends Discord webhook embeds (with game artwork and `@everyone` pings). Runs automatically every 12 hours via **GitHub Actions**—even when your PC is off.

## Features

- **Active & Upcoming Discovery:** Polls Epic's free-promotions endpoint for games that are currently 100% free and games coming soon.
- **Rich Discord Alerts:** Sends color-coded embeds with the game title, direct store link, claim deadline, thumbnail/banner image, and `@everyone` mention.
- **Deduplication (`claims.db`):** Tracks notified games in SQLite so you only get one upcoming heads-up and one live alert per game.
- **Run & Error Logging (`run.log`):** Records timestamped run activity locally and sends a red error embed to Discord if a run fails.
- **Zero-PC Scheduling:** Runs on a 12-hour cron schedule in GitHub Actions and persists `claims.db` back to the repository.

## Project Structure

```text
epic-claimer/
├── .github/workflows/epic.yml   # Scheduled GitHub Actions runner
├── discovery.py                 # Fetches active & upcoming free games + artwork
├── db.py                        # SQLite storage for deduplication
├── notifier.py                  # Discord webhook embed & error alerts
├── run.py                       # Main entry point with logging
├── requirements.txt             # Python dependencies
├── .env                         # Local webhook secret (gitignored)
└── .gitignore
```

## Setup (Local)

1. **Clone the repo and enter the folder:**
   ```bash
   git clone https://github.com/Tscanta/epic-claimer.git
   cd epic-claimer
   ```

2. **Create a virtual environment and install dependencies:**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. **Create a `.env` file** in the project root with your Discord webhook URL:
   ```env
   DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/YOUR_ID/YOUR_TOKEN
   ```

4. **Run it:**
   ```powershell
   python run.py
   ```

## Automated Runs (GitHub Actions)

1. In your GitHub repo, go to **Settings → Secrets and variables → Actions → New repository secret**.
2. Add a secret named `DISCORD_WEBHOOK_URL` with your webhook URL.
3. Open the **Actions** tab, select **Epic Free Games Alert**, and click **Run workflow** to trigger your first run.
4. From there, it runs automatically every 12 hours (`0 */12 * * *` UTC) and commits the updated `claims.db` so duplicates are skipped.

## Note on Auto-Claiming

This repo handles **discovery and notifications** rather than unattended checkout. Epic's web store uses anti-bot/security checks during login and checkout, so alerting via Discord with a direct link is the most reliable way to make sure you never miss a free game.
