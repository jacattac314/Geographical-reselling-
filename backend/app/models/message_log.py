from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, func
from app.database import Base


class MessageLog(Base):
    __tablename__ = "message_log"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user_account.id"), nullable=False, index=True)
    listing_id = Column(Integer, ForeignKey("listing.id"), nullable=False, index=True)
    contact_method = Column(String(50), default="sms")
    message_text = Column(Text, nullable=False)
    sent_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String(50), default="sent")
    external_sid = Column(String(255), nullable=True)
