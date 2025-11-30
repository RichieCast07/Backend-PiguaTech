from sqlalchemy import Column, Integer, Float, String, DateTime, Enum as SAEnum, ForeignKey, Index
from sqlalchemy.sql import func

from src.core.db.connection import Base
import enum


class SensorType(enum.Enum):
    temperature = 'temperature'
    turbidity = 'turbidity'
    water_level = 'water_level'


class ReadingModel(Base):
    __tablename__ = "reading"
    id = Column(Integer, primary_key=True, index=True)
    pond_id = Column(Integer, ForeignKey('pond.id'), nullable=False)
    sensor_type = Column(SAEnum(SensorType, name='sensor_types'), nullable=False)
    value = Column(Float, nullable=False)
    reading_date = Column(DateTime, server_default=func.now())

    __table_args__ = (
        Index('idx_reading_pond', 'pond_id'),
        Index('idx_reading_date', 'reading_date'),
        Index('idx_reading_sensor_type', 'sensor_type'),
        Index('idx_reading_pond_date', 'pond_id', 'reading_date'),
    )
