from sqlalchemy.orm import Session
from typing import List, Optional
from src.domain.entities.repair_order import RepairOrder
from src.infrastructure.persistence.models.repair_order_model import RepairOrderModel
from src.domain.ports.repositories.repair_order_repository import RepairOrderRepository
from src.infrastructure.persistence.mappers.order_mapper import OrderMapper


class RepairOrderRepositoryImpl(RepairOrderRepository):
    def __init__(self, db: Session, mapper: OrderMapper):
        self.db = db
        self.mapper = mapper

    async def save(self, order: RepairOrder) -> None:
        existing = self.db.query(RepairOrderModel).filter_by(
            order_id=order.order_id).first()

        if existing:
            self.mapper.update_model(existing, order)
        else:
            new_model = self.mapper.get_model(order)
            self.db.add(new_model)

        self.db.commit()

    async def get_by_id(self, order_id: str) -> Optional[RepairOrder]:
        model = self.db.query(RepairOrderModel).filter_by(
            order_id=order_id).first()

        if not model:
            return None

        return self.mapper.get_repair_domain(model)

    async def get_all(self) -> List[RepairOrder]:
        models = self.db.query(RepairOrderModel).all()
        return [self.mapper.get_repair_domain(m) for m in models]

    async def delete(self, order_id: str) -> bool:
        num_deleted = self.db.query(RepairOrderModel).filter_by(
            order_id=order_id).delete()
        self.db.commit()
        return num_deleted > 0

    async def exists(self, order_id: str) -> bool:
        query = self.db.query(RepairOrderModel).filter_by(order_id=order_id)
        return query.first() is not None
