from abc import ABC, abstractmethod
from typing import List, Optional
from dataclasses import dataclass

from src.application.dtos.command_dto import CommandDTO
from src.application.dtos.response_dto import EventDTO, ErrorDTO
from src.domain.ports.repositories.repair_order_repository import RepairOrderRepository
from src.domain.entities.repair_order import RepairOrder
from src.domain.enums.order_status_response import OrderStatusResponse


@dataclass
class UseCaseResult:

    order_id: Optional[str]
    events: List[EventDTO]
    error: Optional[ErrorDTO] = None

    @classmethod
    def ok(cls, order_id: str, events: List[EventDTO]):
        return cls(order_id=order_id, events=events, error=None)

    @classmethod
    def fail(cls, op: str, order_id: str, code: str, message: str):
        return cls(
            order_id=order_id,
            events=[],
            error=ErrorDTO(op=op, order_id=order_id,
                           code=code, message=message)
        )


class BaseUseCase(ABC):

    def __init__(self, repository: RepairOrderRepository):
        self.repository = repository

    @abstractmethod
    async def execute(self, cmd: CommandDTO) -> UseCaseResult:
        ...

    def _map_events(self, order: RepairOrder) -> List[EventDTO]:
        return [
            EventDTO(
                order_id=order.order_id,
                event_type=evt.event_type,
                timestamp=evt.timestamp,
                metadata=evt.meta_data
            )
            for evt in order.events
        ]

    def _new_events(self, order: RepairOrder, prev_count: int) -> List[EventDTO]:
        new_events = order.events[prev_count:]
        return [
            EventDTO(
                order_id=order.order_id,
                event_type=evt.event_type,
                timestamp=evt.timestamp,
                metadata=evt.meta_data
            )
            for evt in new_events
            if evt.event_type in OrderStatusResponse
        ]
