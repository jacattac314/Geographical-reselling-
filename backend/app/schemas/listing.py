from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from decimal import Decimal


class ListingOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    price: Optional[Decimal]
    is_negotiable: bool
    location_lat: Optional[float]
    location_lng: Optional[float]
    marketplace_source: str
    external_id: Optional[str]
    source_url: Optional[str]
    images: List[str]
    category_id: Optional[int]
    status: str
    extracted_tags: Dict[str, Any]
    cv_labels: List[str]
    ingested_at: datetime

    class Config:
        from_attributes = True


class ListingFilter(BaseModel):
    lat: float
    lng: float
    radius_km: float = 25.0
    category_id: Optional[int] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    page: int = 1
    limit: int = 20
