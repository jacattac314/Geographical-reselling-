import math
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, select
from app.models.listing import Listing


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


async def listings_within_radius(
    db: AsyncSession,
    lat: float,
    lng: float,
    radius_km: float,
    category_id: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    page: int = 1,
    limit: int = 20,
) -> List[Listing]:
    radius_m = radius_km * 1000
    offset = (page - 1) * limit

    where_clauses = [
        "l.status = 'active'",
        "l.geo_point IS NOT NULL",
        f"ST_DWithin(l.geo_point, ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)::geography, :radius_m)",
    ]
    params: dict = {"lat": lat, "lng": lng, "radius_m": radius_m, "limit": limit, "offset": offset}

    if category_id is not None:
        where_clauses.append("l.category_id = :category_id")
        params["category_id"] = category_id

    if min_price is not None:
        where_clauses.append("l.price >= :min_price")
        params["min_price"] = min_price

    if max_price is not None:
        where_clauses.append("l.price <= :max_price")
        params["max_price"] = max_price

    where_sql = " AND ".join(where_clauses)
    sql = text(f"""
        SELECT l.id FROM listing l
        WHERE {where_sql}
        ORDER BY ST_Distance(l.geo_point, ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)::geography) ASC
        LIMIT :limit OFFSET :offset
    """)

    result = await db.execute(sql, params)
    ids = [row[0] for row in result.fetchall()]

    if not ids:
        return []

    rows = await db.execute(select(Listing).where(Listing.id.in_(ids)))
    listings_map = {l.id: l for l in rows.scalars().all()}
    return [listings_map[i] for i in ids if i in listings_map]
