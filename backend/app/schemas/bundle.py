from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from app.schemas.listing import ListingOut


class BundleCreate(BaseModel):
    title: str
    description: Optional[str] = None


class BundleUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None


class BundleItemAdd(BaseModel):
    listing_id: int
    role: Optional[str] = "complement"


class BundleItemOut(BaseModel):
    listing_id: int
    role: Optional[str]
    added_at: datetime
    listing: Optional[ListingOut] = None

    class Config:
        from_attributes = True


class BundleOut(BaseModel):
    id: int
    creator_user_id: int
    title: str
    description: Optional[str]
    created_at: datetime
    updated_at: datetime
    estimated_value: Optional[Decimal]
    status: str
    items: Optional[List[BundleItemOut]] = []

    class Config:
        from_attributes = True


class BundleSuggestion(BaseModel):
    listings: List[ListingOut]
    category_name: str
    individual_total: float
    estimated_bundle_value: float
    profit_margin: float
    compatibility_score: float
