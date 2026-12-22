import requests
from datetime import datetime, timezone

FREE_GAMES_URL = "https://store-site-backend-static.ak.epicgames.com/freeGamesPromotions"

def _extract_slug(item: dict) -> str | None:
    mappings = item.get("catalogNs", {}).get("mappings") or []
    if mappings:
        slug = mappings[0].get("pageSlug")
        if slug:
            return slug
    return item.get("productSlug") or item.get("urlSlug")

def _extract_image(item: dict) -> str | None:
    images = item.get("keyImages") or []
    preferred = ("OfferImageWide", "DieselStoreFrontWide", "Thumbnail", "OfferImageTall")
    for img_type in preferred:
        for img in images:
            if img.get("type") == img_type and img.get("url"):
                return img["url"]
    return images[0].get("url") if images else None

def get_free_games(locale="en-US", country="IN") -> dict:
    """Returns {'active': [...], 'upcoming': [...]}"""
    params = {"locale": locale, "country": country, "allowCountries": country}
    resp = requests.get(FREE_GAMES_URL, params=params, timeout=15)
    resp.raise_for_status()
    data = resp.json()

    elements = data["data"]["Catalog"]["searchStore"]["elements"]
    now = datetime.now(timezone.utc)
    active_games = []
    upcoming_games = []

    for item in elements:
        promotions = item.get("promotions") or {}
        slug = _extract_slug(item)
        if not slug:
            continue

        url = f"https://store.epicgames.com/en-US/p/{slug}"
        image_url = _extract_image(item)

        # 1. Active free games (currently 100% off)
        active_promos = promotions.get("promotionalOffers") or []
        price_info = item.get("price", {}).get("totalPrice", {})
        if active_promos and price_info.get("discountPrice", 1) == 0:
            offers = active_promos[0].get("promotionalOffers", [])
            if offers:
                start = datetime.fromisoformat(offers[0]["startDate"].replace("Z", "+00:00"))
                end = datetime.fromisoformat(offers[0]["endDate"].replace("Z", "+00:00"))
                if start <= now <= end:
                    active_games.append({
                        "offer_id": item["id"],
                        "title": item["title"],
                        "url": url,
                        "image_url": image_url,
                        "starts_at": start.isoformat(),
                        "ends_at": end.isoformat(),
                        "kind": "ACTIVE",
                    })
                    continue

        # 2. Upcoming free games (coming soon)
        upcoming_promos = promotions.get("upcomingPromotionalOffers") or []
        if upcoming_promos:
            offers = upcoming_promos[0].get("promotionalOffers", [])
            if offers:
                offer = offers[0]
                discount_pct = offer.get("discountSetting", {}).get("discountPercentage", 100)
                if discount_pct == 0:
                    start = datetime.fromisoformat(offer["startDate"].replace("Z", "+00:00"))
                    end = datetime.fromisoformat(offer["endDate"].replace("Z", "+00:00"))
                    upcoming_games.append({
                        "offer_id": item["id"],
                        "title": item["title"],
                        "url": url,
                        "image_url": image_url,
                        "starts_at": start.isoformat(),
                        "ends_at": end.isoformat(),
                        "kind": "UPCOMING",
                    })

    return {"active": active_games, "upcoming": upcoming_games}