from sqlalchemy import Column, Integer, String, ForeignKey
from app.database import Base


class Category(Base):
    __tablename__ = "category"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    parent_id = Column(Integer, ForeignKey("category.id", ondelete="SET NULL"), nullable=True)
