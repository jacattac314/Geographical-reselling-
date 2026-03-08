from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import UserAccount
from app.models.listing import Listing
from app.schemas.listing import ListingOut
from app.services.geo_service import listings_within_radius

router = APIRouter()


@router.get("", response_model=List[ListingOut])
async def get_listings(
    lat: Optional[float] = Query(None),
    lng: Optional[float] = Query(None),
    radius_km: float = Query(25.0),
    category_id: Optional[int] = Query(None),
    min_price: Optional[float] = Query(None),
    max_price: Optional[float] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    search_lat = lat or current_user.location_lat
    search_lng = lng or current_user.location_lng

    if search_lat is None or search_lng is None:
        raise HTTPException(
            status_code=400,
            detail="Provide lat/lng parameters or set your location in your profile",
        )

    listings = await listings_within_radius(
        db=db,
        lat=search_lat,
        lng=search_lng,
        radius_km=radius_km,
        category_id=category_id,
        min_price=min_price,
        max_price=max_price,
        page=page,
        limit=limit,
    )
    return listings


@router.get("/{listing_id}", response_model=ListingOut)
async def get_listing(
    listing_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    result = await db.execute(select(Listing).where(Listing.id == listing_id))
    listing = result.scalar_one_or_none()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    return listing
