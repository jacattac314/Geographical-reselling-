from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from typing import List
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import UserAccount
from app.models.bundle import Bundle, BundleItem
from app.models.listing import Listing
from app.schemas.bundle import BundleCreate, BundleUpdate, BundleOut, BundleItemAdd, BundleItemOut, BundleSuggestion
from app.services.bundle_service import get_suggestions
from app.services.valuation_service import estimate_bundle_value
from app.services.geo_service import listings_within_radius

router = APIRouter()


@router.get("/suggestions", response_model=List[BundleSuggestion])
async def get_bundle_suggestions(
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    if not current_user.location_lat or not current_user.location_lng:
        raise HTTPException(status_code=400, detail="Set your location first via PATCH /users/me")

    listings = await listings_within_radius(
        db=db,
        lat=current_user.location_lat,
        lng=current_user.location_lng,
        radius_km=current_user.preferred_radius_km or 25,
        limit=200,
    )
    return await get_suggestions(db, listings)


@router.get("", response_model=List[BundleOut])
async def list_bundles(
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    result = await db.execute(
        select(Bundle).where(
            Bundle.creator_user_id == current_user.id,
            Bundle.status != "archived",
        ).order_by(Bundle.created_at.desc())
    )
    bundles = result.scalars().all()
    return [BundleOut.model_validate(b) for b in bundles]


@router.post("", response_model=BundleOut, status_code=status.HTTP_201_CREATED)
async def create_bundle(
    body: BundleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    bundle = Bundle(
        creator_user_id=current_user.id,
        title=body.title,
        description=body.description,
    )
    db.add(bundle)
    await db.flush()
    await db.refresh(bundle)
    return BundleOut.model_validate(bundle)


@router.get("/{bundle_id}", response_model=BundleOut)
async def get_bundle(
    bundle_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    result = await db.execute(select(Bundle).where(Bundle.id == bundle_id))
    bundle = result.scalar_one_or_none()
    if not bundle or bundle.creator_user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Bundle not found")

    # Load items
    items_result = await db.execute(select(BundleItem).where(BundleItem.bundle_id == bundle_id))
    items = items_result.scalars().all()

    bundle_out = BundleOut.model_validate(bundle)
    bundle_out.items = [BundleItemOut.model_validate(i) for i in items]
    return bundle_out


@router.patch("/{bundle_id}", response_model=BundleOut)
async def update_bundle(
    bundle_id: int,
    body: BundleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    result = await db.execute(select(Bundle).where(Bundle.id == bundle_id))
    bundle = result.scalar_one_or_none()
    if not bundle or bundle.creator_user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Bundle not found")

    if body.title is not None:
        bundle.title = body.title
    if body.description is not None:
        bundle.description = body.description
    if body.status is not None:
        bundle.status = body.status

    db.add(bundle)
    await db.flush()
    await db.refresh(bundle)
    return BundleOut.model_validate(bundle)


@router.delete("/{bundle_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_bundle(
    bundle_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    result = await db.execute(select(Bundle).where(Bundle.id == bundle_id))
    bundle = result.scalar_one_or_none()
    if not bundle or bundle.creator_user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Bundle not found")

    bundle.status = "archived"
    db.add(bundle)


@router.post("/{bundle_id}/items", response_model=BundleItemOut, status_code=status.HTTP_201_CREATED)
async def add_item_to_bundle(
    bundle_id: int,
    body: BundleItemAdd,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    result = await db.execute(select(Bundle).where(Bundle.id == bundle_id))
    bundle = result.scalar_one_or_none()
    if not bundle or bundle.creator_user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Bundle not found")

    listing_result = await db.execute(select(Listing).where(Listing.id == body.listing_id))
    if not listing_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Listing not found")

    # Check not already in bundle
    existing = await db.execute(
        select(BundleItem).where(
            BundleItem.bundle_id == bundle_id,
            BundleItem.listing_id == body.listing_id,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Listing already in bundle")

    item = BundleItem(bundle_id=bundle_id, listing_id=body.listing_id, role=body.role)
    db.add(item)
    await db.flush()

    # Recalculate estimated value
    all_items = await db.execute(select(BundleItem).where(BundleItem.bundle_id == bundle_id))
    item_rows = all_items.scalars().all()
    listing_ids = [i.listing_id for i in item_rows]

    listings = await db.execute(select(Listing).where(Listing.id.in_(listing_ids)))
    prices = [float(l.price) for l in listings.scalars().all() if l.price]
    valuation = estimate_bundle_value(prices)
    bundle.estimated_value = valuation["estimated_bundle_value"]
    db.add(bundle)

    await db.refresh(item)
    return BundleItemOut.model_validate(item)


@router.delete("/{bundle_id}/items/{listing_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_item_from_bundle(
    bundle_id: int,
    listing_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    result = await db.execute(select(Bundle).where(Bundle.id == bundle_id))
    bundle = result.scalar_one_or_none()
    if not bundle or bundle.creator_user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Bundle not found")

    await db.execute(
        delete(BundleItem).where(
            BundleItem.bundle_id == bundle_id,
            BundleItem.listing_id == listing_id,
        )
    )
