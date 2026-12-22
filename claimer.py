import time
from pathlib import Path
from playwright.sync_api import sync_playwright
from discovery import get_active_free_games
from db import init_db, is_claimed, record_status

PROFILE_DIR = Path("./chrome_profile").resolve()

def claim_epic_game(page, game: dict) -> str:
    print(f"Checking: {game['title']}")
    page.goto(game["url"], wait_until="domcontentloaded", timeout=30000)
    time.sleep(5)  # Give Epic's JS a bit more time to render buttons

    # Always save a before-click screenshot if we're debugging
    page.screenshot(path=f"debug_before_{game['offer_id']}.png")

    owned_btn = page.get_by_role("button", name="In Library")
    if owned_btn.count() > 0:
        return "CLAIMED"

    get_btn = page.get_by_role("button", name="Get")
    if get_btn.count() == 0:
        print("-> Could not find 'Get' button. Check debug_before screenshot.")
        return "NEEDS_MANUAL_CLAIM"

    get_btn.first.click()
    time.sleep(5)

    # Check both main page and any checkout iframe
    for frame in page.frames:
        place_order = frame.get_by_role("button", name="Place Order")
        if place_order.count() > 0:
            place_order.first.click()
            time.sleep(5)
            return "CLAIMED"

    page.screenshot(path=f"debug_after_{game['offer_id']}.png")
    print("-> Clicked 'Get', but did not see 'Place Order'. Check debug_after screenshot.")
    return "NEEDS_MANUAL_CLAIM"

def main():
    init_db()
    games = get_active_free_games()
    if not games:
        print("No active free games found.")
        return

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=str(PROFILE_DIR),
            headless=False,
            viewport={"width": 1280, "height": 800},
        )
        page = context.pages[0] if context.pages else context.new_page()

        # First run: log in manually if needed
        page.goto("https://store.epicgames.com/en-US/free-games", wait_until="domcontentloaded")
        input("If you aren't logged in, log in now in the browser window, then press Enter here...")

        for game in games:
            if is_claimed(game["offer_id"]):
                print(f"Skipping (already recorded): {game['title']}")
                continue

            status = claim_epic_game(page, game)
            record_status(game["offer_id"], game["title"], game["url"], status)
            print(f"-> {game['title']}: {status}")

        context.close()

if __name__ == "__main__":
    main()