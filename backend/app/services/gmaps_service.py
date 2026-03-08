"""Google Maps Geocoding service."""
import httpx
from typing import Optional, Tuple
from app.config import settings

GEOCODING_URL = "https://maps.googleapis.com/maps/api/geocode/json"


async def geocode_address(address: str) -> Optional[Tuple[float, float]]:
    """
    Convert a human-readable address to (lat, lng).

    Returns None if not configured or request fails.
    """
    if not settings.GOOGLE_MAPS_API_KEY:
        return None

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                GEOCODING_URL,
                params={"address": address, "key": settings.GOOGLE_MAPS_API_KEY},
            )
            resp.raise_for_status()
            data = resp.json()
    except Exception:
        return None

    if data.get("status") != "OK":
        return None

    results = data.get("results", [])
    if not results:
        return None

    location = results[0]["geometry"]["location"]
    return location["lat"], location["lng"]
