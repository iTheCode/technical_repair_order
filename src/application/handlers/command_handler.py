from typing import List, Optional
from src.application.services.order_application_service import OrderApplicationService
from src.application.dtos.command_dto import CommandDTO
from src.application.dtos.response_dto import ProcessingResultDTO, OrderSummaryDTO, EventDTO


class CommandHandler:

    def __init__(self, service: OrderApplicationService):
        self._service = service

    async def process_batch(self, commands: List[CommandDTO]) -> ProcessingResultDTO:
        if not commands:
            return ProcessingResultDTO(orders=[], events=[], errors=[])
        return await self._service.process_commands(commands)

    async def process_single(self, command: CommandDTO) -> ProcessingResultDTO:
        return await self.process_batch([command])

    async def get_order(self, order_id: str) -> Optional[OrderSummaryDTO]:
        return await self._service.get_order(order_id)

    async def get_all_orders(self) -> List[OrderSummaryDTO]:
        return await self._service.get_all_orders()

    async def get_order_events(self, order_id: str) -> List[EventDTO]:
        return await self._service.get_order_events(order_id)

    async def order_exists(self, order_id: str) -> bool:
        return await self._service.order_exists(order_id)
