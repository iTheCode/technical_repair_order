from typing import List, Optional
from src.domain.entities.repair_order import RepairOrder
from src.domain.ports.repositories.repair_order_repository import RepairOrderRepository


class InMemoryRepairOrderRepository(RepairOrderRepository):
    def __init__(self):
        self._storage = {}

    async def save(self, repair_order: RepairOrder) -> None:
        self._storage[repair_order.order_id] = repair_order

    async def get_by_id(self, order_id: str) -> Optional[RepairOrder]:
        return self._storage.get(order_id)

    async def get_all(self) -> List[RepairOrder]:
        return list(self._storage.values())

    async def delete(self, order_id: str) -> bool:
        if order_id in self._storage:
            del self._storage[order_id]
            return True
        return False

    async def exists(self, order_id: str) -> bool:
        return order_id in self._storage
