"""Computer vision labeler using Google Cloud Vision API."""
import httpx
from typing import List
from app.config import settings

VISION_API_URL = "https://vision.googleapis.com/v1/images:annotate"
CONFIDENCE_THRESHOLD = 0.7


async def label_image(image_url: str) -> List[str]:
    """
    Call Google Cloud Vision API to get labels for an image URL.

    Returns list of label strings above confidence threshold.
    Falls back to empty list if API key is missing or request fails.
    """
    if not settings.GOOGLE_CLOUD_API_KEY:
        return []

    if not image_url or not image_url.startswith("http"):
        return []

    payload = {
        "requests": [
            {
                "image": {"source": {"imageUri": image_url}},
                "features": [{"type": "LABEL_DETECTION", "maxResults": 10}],
            }
        ]
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                VISION_API_URL,
                params={"key": settings.GOOGLE_CLOUD_API_KEY},
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()
    except Exception:
        return []

    labels = []
    responses = data.get("responses", [])
    if responses:
        for annotation in responses[0].get("labelAnnotations", []):
            if annotation.get("score", 0) >= CONFIDENCE_THRESHOLD:
                labels.append(annotation["description"].lower())

    return labels
