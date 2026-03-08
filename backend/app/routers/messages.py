from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import UserAccount
from app.models.listing import Listing
from app.models.message_log import MessageLog
from app.schemas.message import MessageSend, MessageOut
from app.services.twilio_service import send_sms

router = APIRouter()


@router.post("/send", response_model=MessageOut)
async def send_message(
    body: MessageSend,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    result = await db.execute(select(Listing).where(Listing.id == body.listing_id))
    listing = result.scalar_one_or_none()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")

    external_sid = None
    status = "pending"

    if body.phone_number:
        external_sid = await send_sms(body.phone_number, body.message_text)
        status = "sent" if external_sid else "failed"

    log = MessageLog(
        user_id=current_user.id,
        listing_id=body.listing_id,
        contact_method="sms",
        message_text=body.message_text,
        status=status,
        external_sid=external_sid,
    )
    db.add(log)
    await db.flush()
    await db.refresh(log)
    return log
