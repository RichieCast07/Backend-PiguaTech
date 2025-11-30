from sqlalchemy.orm import Session
from src.api.ponds.domain.pond_repository import PondRepository
from src.api.ponds.domain.pond import Pond
from typing import Optional, List

# Import canonical PondModel from models.py
from src.api.ponds.infrastructure.models import PondModel


class PondMySQLRepository(PondRepository):
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, pond_id: int) -> Optional[Pond]:
        pond = self.db.query(PondModel).filter(PondModel.id == pond_id).first()
        return self._to_domain(pond) if pond else None

    def create(self, pond: Pond) -> Pond:
        db_pond = PondModel(
            farmer_id=pond.farmer_id,
            name=pond.name,
            location=pond.location,
            description=pond.description,
            water_volume_m3=pond.water_volume_m3
        )
        self.db.add(db_pond)
        self.db.commit()
        self.db.refresh(db_pond)
        return self._to_domain(db_pond)

    def list_by_farmer(self, farmer_id: int) -> List[Pond]:
        ponds = self.db.query(PondModel).filter(
            PondModel.farmer_id == farmer_id).all()
        return [self._to_domain(p) for p in ponds]

    def _to_domain(self, pond_model: PondModel) -> Pond:
        return Pond(
            id=pond_model.id,
            farmer_id=pond_model.farmer_id,
            name=pond_model.name,
            location=pond_model.location,
            description=pond_model.description,
            water_volume_m3=pond_model.water_volume_m3,
            created_at=pond_model.created_at
        )
