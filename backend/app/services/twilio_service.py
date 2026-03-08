"""Twilio SMS messaging service."""
from typing import Optional
from app.config import settings

try:
    from twilio.rest import Client as TwilioClient
    _twilio_available = True
except ImportError:
    _twilio_available = False


async def send_sms(to_number: str, message: str) -> Optional[str]:
    """
    Send an SMS via Twilio.

    Returns the Twilio message SID on success, None if not configured.
    """
    if not _twilio_available:
        return None
    if not settings.TWILIO_ACCOUNT_SID or not settings.TWILIO_AUTH_TOKEN:
        return None
    if not settings.TWILIO_FROM_NUMBER:
        return None

    try:
        client = TwilioClient(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        message_obj = client.messages.create(
            body=message,
            from_=settings.TWILIO_FROM_NUMBER,
            to=to_number,
        )
        return message_obj.sid
    except Exception:
        return None
