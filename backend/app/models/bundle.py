from sqlalchemy import Column, Integer, String, Numeric, Text, DateTime, ForeignKey, func
from app.database import Base


class Bundle(Base):
    __tablename__ = "bundle"

    id = Column(Integer, primary_key=True, index=True)
    creator_user_id = Column(Integer, ForeignKey("user_account.id"), nullable=False, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    estimated_value = Column(Numeric(10, 2), nullable=True)
    status = Column(String(50), default="draft")


class BundleItem(Base):
    __tablename__ = "bundle_item"

    bundle_id = Column(Integer, ForeignKey("bundle.id", ondelete="CASCADE"), primary_key=True)
    listing_id = Column(Integer, ForeignKey("listing.id", ondelete="CASCADE"), primary_key=True, index=True)
    role = Column(String(100), nullable=True)
    added_at = Column(DateTime(timezone=True), server_default=func.now())
