from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import UserAccount
from app.schemas.user import UserOut, UserUpdate

router = APIRouter()


@router.get("/me", response_model=UserOut)
async def get_me(current_user: UserAccount = Depends(get_current_user)):
    return current_user


@router.patch("/me", response_model=UserOut)
async def update_me(
    body: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    if body.name is not None:
        current_user.name = body.name
    if body.location_lat is not None:
        current_user.location_lat = body.location_lat
    if body.location_lng is not None:
        current_user.location_lng = body.location_lng
    if body.preferred_radius_km is not None:
        current_user.preferred_radius_km = body.preferred_radius_km

    db.add(current_user)
    await db.flush()
    await db.refresh(current_user)
    return current_user
