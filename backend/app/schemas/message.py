from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class MessageSend(BaseModel):
    listing_id: int
    message_text: str
    phone_number: Optional[str] = None


class MessageOut(BaseModel):
    id: int
    listing_id: int
    contact_method: str
    message_text: str
    sent_at: datetime
    status: str
    external_sid: Optional[str]

    class Config:
        from_attributes = True
