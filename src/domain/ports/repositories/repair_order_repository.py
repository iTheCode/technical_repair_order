from abc import ABC, abstractmethod
from src.domain.entities.repair_order import RepairOrder
from typing import List, Optional


class RepairOrderRepository(ABC):

    @abstractmethod
    async def save(self, repair_order: RepairOrder):
        raise NotImplementedError

    @abstractmethod
    async def get_by_id(self, id: str) -> Optional[RepairOrder]:
        raise NotImplementedError

    @abstractmethod
    async def get_all(self) -> List[RepairOrder]:
        raise NotImplementedError

    @abstractmethod
    async def delete(self, id: str) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def exists(self, id: str) -> bool:
        raise NotImplementedError
