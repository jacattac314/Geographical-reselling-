from sqlalchemy import Column, Integer, String, Numeric, Boolean, Text, DateTime, Float, ForeignKey, func
from sqlalchemy.dialects.postgresql import JSONB
from geoalchemy2 import Geography
from app.database import Base


class Listing(Base):
    __tablename__ = "listing"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Numeric(10, 2), nullable=True)
    is_negotiable = Column(Boolean, default=False)
    location_lat = Column(Float, nullable=True)
    location_lng = Column(Float, nullable=True)
    geo_point = Column(Geography(geometry_type="POINT", srid=4326), nullable=True)
    marketplace_source = Column(String(50), nullable=False, default="ebay")
    external_id = Column(String(255), nullable=True)
    source_url = Column(String(1000), nullable=True)
    images = Column(JSONB, default=list)
    category_id = Column(Integer, ForeignKey("category.id"), nullable=True)
    status = Column(String(50), default="active")
    extracted_tags = Column(JSONB, default=dict)
    cv_labels = Column(JSONB, default=list)
    ingested_at = Column(DateTime(timezone=True), server_default=func.now())
