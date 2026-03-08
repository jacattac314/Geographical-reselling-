"""Background task: fetch eBay listings and run ML pipeline."""
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models.listing import Listing
from app.models.category import Category
from app.services.ebay_service import search_local_listings
from app.ml.pipeline import process_listing


async def run_ebay_ingest(
    query: str,
    lat: float,
    lng: float,
    radius_km: int = 25,
) -> dict:
    """
    Fetch eBay listings, process with ML pipeline, upsert to database.

    Returns: {ingested: int, skipped: int, errors: int}
    """
    raw_items = await search_local_listings(query=query, lat=lat, lng=lng, radius_km=radius_km)

    stats = {"ingested": 0, "skipped": 0, "errors": 0}

    async with AsyncSessionLocal() as db:
        try:
            # Build category name -> id mapping
            cat_result = await db.execute(select(Category))
            cat_map = {c.name.lower(): c.id for c in cat_result.scalars().all()}

            for item in raw_items:
                try:
                    external_id = item.get("external_id")
                    if not external_id:
                        stats["errors"] += 1
                        continue

                    # Check if already ingested
                    existing = await db.execute(
                        select(Listing).where(
                            Listing.marketplace_source == "ebay",
                            Listing.external_id == external_id,
                        )
                    )
                    if existing.scalar_one_or_none():
                        stats["skipped"] += 1
                        continue

                    # Run ML pipeline
                    ml_result = await process_listing(
                        title=item["title"],
                        description=item.get("description", ""),
                        image_urls=item.get("images", []),
                    )

                    # Resolve category
                    category_name = item.get("category_name", "").lower()
                    category_id = cat_map.get(category_name)

                    listing = Listing(
                        title=item["title"],
                        description=item.get("description"),
                        price=item.get("price"),
                        marketplace_source="ebay",
                        external_id=external_id,
                        source_url=item.get("source_url"),
                        images=item.get("images", []),
                        category_id=category_id,
                        status="active",
                        extracted_tags=ml_result["extracted_tags"],
                        cv_labels=ml_result["cv_labels"],
                        location_lat=lat,
                        location_lng=lng,
                    )
                    db.add(listing)
                    stats["ingested"] += 1

                except Exception:
                    stats["errors"] += 1
                    continue

            await db.commit()
        except Exception:
            await db.rollback()
            raise

    return stats
