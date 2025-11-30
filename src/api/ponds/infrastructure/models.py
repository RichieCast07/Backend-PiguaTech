from sqlalchemy import Column, Integer, String, ForeignKey, Float, DateTime, Text, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from src.core.db.connection import Base


class PondModel(Base):
    __tablename__ = 'pond'
    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    name = Column(String(255), nullable=False)
    location = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    water_volume_m3 = Column(Float, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    __table_args__ = (
        Index('idx_pond_farmer', 'farmer_id'),
        Index('idx_pond_name', 'name'),
    )