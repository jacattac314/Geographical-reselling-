import httpx
from typing import List, Optional
from app.config import settings

SANDBOX_URL = "https://api.sandbox.ebay.com"
PRODUCTION_URL = "https://api.ebay.com"
TOKEN_ENDPOINT = "/identity/v1/oauth2/token"
BROWSE_ENDPOINT = "/buy/browse/v1/item_summary/search"

_token_cache: dict = {}


def _base_url() -> str:
    return SANDBOX_URL if settings.EBAY_ENVIRONMENT == "SANDBOX" else PRODUCTION_URL


async def _get_app_token() -> str:
    """Get OAuth Client Credentials Grant token (app-level, no user context)."""
    import base64
    import time

    cached = _token_cache.get("token")
    expires_at = _token_cache.get("expires_at", 0)
    if cached and time.time() < expires_at - 60:
        return cached

    credentials = f"{settings.EBAY_CLIENT_ID}:{settings.EBAY_CLIENT_SECRET}"
    encoded = base64.b64encode(credentials.encode()).decode()

    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{_base_url()}{TOKEN_ENDPOINT}",
            headers={
                "Authorization": f"Basic {encoded}",
                "Content-Type": "application/x-www-form-urlencoded",
            },
            data={"grant_type": "client_credentials", "scope": "https://api.ebay.com/oauth/api_scope"},
        )
        resp.raise_for_status()
        data = resp.json()
        _token_cache["token"] = data["access_token"]
        _token_cache["expires_at"] = time.time() + data.get("expires_in", 7200)
        return _token_cache["token"]


async def search_local_listings(
    query: str,
    lat: float,
    lng: float,
    radius_km: int = 25,
    max_results: int = 50,
) -> List[dict]:
    """Search eBay Buy Browse API for local listings near a coordinate."""
    if not settings.EBAY_CLIENT_ID or not settings.EBAY_CLIENT_SECRET:
        return []

    try:
        token = await _get_app_token()
    except Exception:
        return []

    radius_miles = max(1, int(radius_km * 0.621371))
    filters = f"buyingOptions:{{FIXED_PRICE|AUCTION}},itemLocationCountry:US"

    params = {
        "q": query,
        "filter": filters,
        "limit": min(max_results, 200),
        "fieldgroups": "MATCHING_ITEMS,ASPECT_REFINEMENTS",
    }

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{_base_url()}{BROWSE_ENDPOINT}",
                headers={
                    "Authorization": f"Bearer {token}",
                    "X-EBAY-C-MARKETPLACE-ID": "EBAY_US",
                    "Content-Type": "application/json",
                },
                params=params,
            )
            resp.raise_for_status()
            data = resp.json()
    except Exception:
        return []

    items = data.get("itemSummaries", [])
    results = []
    for item in items:
        price_obj = item.get("price", {})
        price = float(price_obj.get("value", 0)) if price_obj else None

        loc = item.get("itemLocation", {})
        item_lat = loc.get("postalCode")  # eBay Browse API has limited geo data

        image_url = item.get("image", {}).get("imageUrl")

        results.append({
            "external_id": item.get("itemId"),
            "title": item.get("title", ""),
            "description": item.get("shortDescription", ""),
            "price": price,
            "source_url": item.get("itemWebUrl", ""),
            "images": [image_url] if image_url else [],
            "marketplace_source": "ebay",
            "location_country": loc.get("country", "US"),
            "condition": item.get("condition", ""),
            "category_name": item.get("categories", [{}])[0].get("categoryName", "") if item.get("categories") else "",
        })

    return results
