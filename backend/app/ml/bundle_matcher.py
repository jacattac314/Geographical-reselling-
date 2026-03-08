"""Bundle matcher: finds compatible listings to form bundles."""
from typing import List, Tuple, Optional
from app.models.listing import Listing
from app.services.geo_service import haversine_km

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    import numpy as np
    _sklearn_available = True
except ImportError:
    _sklearn_available = False


def _listing_text(listing: Listing) -> str:
    """Combine tags and labels into a single text representation."""
    tags = listing.extracted_tags or {}
    keywords = tags.get("keywords", [])
    cv_labels = listing.cv_labels or []
    parts = keywords + cv_labels
    if tags.get("item_type"):
        parts.insert(0, tags["item_type"])
    if tags.get("brand"):
        parts.insert(0, tags["brand"])
    return " ".join(str(p) for p in parts)


def _keyword_overlap_score(anchor: Listing, candidate: Listing) -> float:
    """Compute keyword overlap using TF-IDF cosine similarity."""
    a_text = _listing_text(anchor)
    c_text = _listing_text(candidate)

    if not a_text.strip() or not c_text.strip():
        return 0.0

    if _sklearn_available:
        try:
            vectorizer = TfidfVectorizer()
            matrix = vectorizer.fit_transform([a_text, c_text])
            score = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
            return float(score)
        except Exception:
            pass

    # Fallback: Jaccard similarity
    a_words = set(a_text.lower().split())
    c_words = set(c_text.lower().split())
    if not a_words or not c_words:
        return 0.0
    intersection = len(a_words & c_words)
    union = len(a_words | c_words)
    return intersection / union if union > 0 else 0.0


def _category_score(anchor: Listing, candidate: Listing) -> float:
    """Score based on category match."""
    if anchor.category_id is None or candidate.category_id is None:
        return 0.0
    if anchor.category_id == candidate.category_id:
        return 1.0
    return 0.0


def _geo_proximity_score(
    anchor: Listing,
    candidate: Listing,
    max_radius_km: float = 25.0,
) -> float:
    """Score: 1.0 if same location, 0.0 if at max_radius_km."""
    if (
        anchor.location_lat is None
        or anchor.location_lng is None
        or candidate.location_lat is None
        or candidate.location_lng is None
    ):
        return 0.5

    dist = haversine_km(
        anchor.location_lat, anchor.location_lng,
        candidate.location_lat, candidate.location_lng,
    )
    return max(0.0, 1.0 - dist / max_radius_km)


def find_compatible_listings(
    anchor: Listing,
    candidates: List[Listing],
    max_radius_km: float = 25.0,
) -> List[Tuple[Listing, float]]:
    """
    For a given anchor listing, score and rank candidate listings by compatibility.

    Score = 0.4 * category_match + 0.4 * keyword_overlap + 0.2 * geo_proximity

    Returns list of (listing, score) sorted descending by score.
    """
    scored = []
    for candidate in candidates:
        if candidate.id == anchor.id:
            continue

        cat_score = _category_score(anchor, candidate)
        kw_score = _keyword_overlap_score(anchor, candidate)
        geo_score = _geo_proximity_score(anchor, candidate, max_radius_km)

        total = 0.4 * cat_score + 0.4 * kw_score + 0.2 * geo_score
        scored.append((candidate, round(total, 4)))

    scored.sort(key=lambda x: x[1], reverse=True)
    return scored


def group_listings_by_category(listings: List[Listing]) -> dict:
    """Group listings by category_id."""
    groups: dict = {}
    for listing in listings:
        key = listing.category_id or 0
        if key not in groups:
            groups[key] = []
        groups[key].append(listing)
    return groups
