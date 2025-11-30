from sqlalchemy import Column, Integer, Float, Date, ForeignKey, UniqueConstraint, Index
from sqlalchemy.orm import relationship
from src.core.db.connection import Base


class BiomassModel(Base):
    __tablename__ = "biomass"
    id = Column(Integer, primary_key=True, index=True)
    pond_id = Column(Integer, ForeignKey("pond.id"), nullable=False)
    estimated_weight_kg = Column(Float, nullable=False)
    calculation_date = Column(Date, nullable=False)

    __table_args__ = (
        UniqueConstraint('pond_id', 'calculation_date', name='uq_biomass_pond_date'),
        Index('idx_biomass_pond', 'pond_id'),
        Index('idx_biomass_date', 'calculation_date'),
    )
