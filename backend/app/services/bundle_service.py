"""Bundle creation, scoring, and suggestion logic."""
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.listing import Listing
from app.models.category import Category
from app.ml.bundle_matcher import find_compatible_listings, group_listings_by_category
from app.services.valuation_service import estimate_bundle_value
from app.schemas.bundle import BundleSuggestion


async def get_suggestions(
    db: AsyncSession,
    listings: List[Listing],
    max_suggestions: int = 10,
) -> List[BundleSuggestion]:
    """
    Generate bundle suggestions from a list of nearby listings.

    Strategy:
    1. Group listings by category
    2. For each category group with >= 2 items, find top compatible pairs
    3. Score each candidate bundle by profit potential
    4. Return top N suggestions sorted by profit margin
    """
    if not listings:
        return []

    # Fetch category names
    category_ids = list({l.category_id for l in listings if l.category_id})
    cat_map = {}
    if category_ids:
        result = await db.execute(select(Category).where(Category.id.in_(category_ids)))
        for cat in result.scalars().all():
            cat_map[cat.id] = cat.name

    groups = group_listings_by_category(listings)
    suggestions = []

    for cat_id, group in groups.items():
        if len(group) < 2:
            continue

        category_name = cat_map.get(cat_id, "")

        # Use first listing as anchor, find top 4 compatible
        anchor = group[0]
        candidates = group[1:]
        scored = find_compatible_listings(anchor, candidates)

        # Form bundle from anchor + top 3 compatible
        bundle_listings = [anchor] + [l for l, s in scored[:3] if s > 0.1]
        if len(bundle_listings) < 2:
            continue

        prices = [float(l.price) for l in bundle_listings if l.price]
        valuation = estimate_bundle_value(prices, category_name)
        avg_score = sum(s for _, s in scored[:3]) / max(len(scored[:3]), 1)

        from app.schemas.listing import ListingOut
        suggestions.append(
            BundleSuggestion(
                listings=[ListingOut.model_validate(l) for l in bundle_listings],
                category_name=category_name,
                individual_total=valuation["individual_total"],
                estimated_bundle_value=valuation["estimated_bundle_value"],
                profit_margin=valuation["profit_margin"],
                compatibility_score=round(avg_score, 4),
            )
        )

    # Sort by profit margin descending
    suggestions.sort(key=lambda s: s.profit_margin, reverse=True)
    return suggestions[:max_suggestions]
