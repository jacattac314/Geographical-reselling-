from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.dependencies import get_current_user
from app.models.user import UserAccount
from app.tasks.ingest_task import run_ebay_ingest

router = APIRouter()


class IngestRequest(BaseModel):
    query: str
    radius_km: Optional[int] = None
    lat: Optional[float] = None
    lng: Optional[float] = None


@router.post("/ebay")
async def ingest_ebay(
    body: IngestRequest,
    background_tasks: BackgroundTasks,
    current_user: UserAccount = Depends(get_current_user),
):
    """Trigger a background eBay ingest for the given query and location."""
    lat = body.lat or current_user.location_lat
    lng = body.lng or current_user.location_lng
    radius_km = body.radius_km or current_user.preferred_radius_km or 25

    if lat is None or lng is None:
        raise HTTPException(
            status_code=400,
            detail="Provide lat/lng or set your location in your profile",
        )

    background_tasks.add_task(
        run_ebay_ingest,
        query=body.query,
        lat=lat,
        lng=lng,
        radius_km=radius_km,
    )

    return {
        "status": "ingest_started",
        "query": body.query,
        "lat": lat,
        "lng": lng,
        "radius_km": radius_km,
    }
