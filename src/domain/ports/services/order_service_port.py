from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime
from src.domain.entities.repair_order import RepairOrder
from src.domain.value_objects.money import Money


class OrderServicePort(ABC):
    @abstractmethod
    async def create_order(self, order_id: str, customer: str, vehicle: str, timestamp: datetime) -> RepairOrder: ...

    @abstractmethod
    async def add_service(self, order_id: str, description: str, labor_cost: Money,
                         components: List[dict], timestamp: datetime) -> RepairOrder: ...

    @abstractmethod
    async def set_diagnosed(self, order_id: str, timestamp: datetime) -> RepairOrder: ...

    @abstractmethod
    async def authorize(self, order_id: str, timestamp: datetime) -> RepairOrder: ...

    @abstractmethod
    async def start_progress(self, order_id: str, timestamp: datetime) -> RepairOrder: ...

    @abstractmethod
    async def set_real_cost(self, order_id: str, service_index: int, real_cost: Money,
                           is_completed: bool, timestamp: datetime,
                           component_index: Optional[int] = None) -> RepairOrder: ...

    @abstractmethod
    async def try_complete(self, order_id: str, timestamp: datetime) -> RepairOrder: ...

    @abstractmethod
    async def reauthorize(self, order_id: str, new_amount: Money, timestamp: datetime) -> RepairOrder: ...

    @abstractmethod
    async def deliver(self, order_id: str, timestamp: datetime) -> RepairOrder: ...

    @abstractmethod
    async def cancel(self, order_id: str, reason: str, timestamp: datetime) -> RepairOrder: ...

    @abstractmethod
    async def get_order(self, order_id: str) -> Optional[RepairOrder]: ...

    @abstractmethod
    async def get_all_orders(self) -> List[RepairOrder]: ...

    @abstractmethod
    async def get_orders_by_status(self, status: str) -> List[RepairOrder]: ...
