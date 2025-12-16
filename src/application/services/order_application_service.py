from typing import List, Optional

from src.application.use_cases import USE_CASES
from src.application.use_cases.base import UseCaseResult
from src.application.dtos.command_dto import CommandDTO
from src.application.dtos.response_dto import ProcessingResultDTO, OrderSummaryDTO, EventDTO
from src.domain.ports.repositories.repair_order_repository import RepairOrderRepository
from src.domain.entities.repair_order import RepairOrder
from src.domain.enums.error_code import ErrorCode
from src.domain.exceptions.domain_exceptions import DomainException


class OrderApplicationService:
    def __init__(self, repository: RepairOrderRepository):
        self.repository = repository
        self._use_cases = USE_CASES

    async def process_commands(self, commands: List[CommandDTO]) -> ProcessingResultDTO:
        events, errors, order_ids = [], [], set()

        for cmd in commands:
            result = await self.run_command(cmd)
            events.extend(result.events)
            if result.error:
                errors.append(result.error)
            if result.order_id:
                order_ids.add(result.order_id)

        orders = [self._to_summary(await self.repository.get_by_id(oid))
                  for oid in order_ids if await self.repository.get_by_id(oid)]

        return ProcessingResultDTO(orders=orders, events=events, errors=errors)

    async def run_command(self, cmd: CommandDTO):
        op = cmd.op
        order_id_fallback = cmd.get_order_id() or "UNKNOWN"

        if op not in self._use_cases:
            return UseCaseResult.fail(
                op=op,
                order_id=order_id_fallback,
                code=ErrorCode.INVALID_OP.value,
                message=f"Operación '{op}' no soportada"
            )

        use_case = self._use_cases[op](repository=self.repository)

        try:
            return await use_case.execute(cmd)
        except DomainException as e:
            return UseCaseResult.fail(
                op=op,
                order_id=e.order_id or order_id_fallback,
                code=e.code.value,
                message=e.message
            )
        except Exception as e:
            return UseCaseResult.fail(
                op=op,
                order_id=order_id_fallback,
                code=ErrorCode.INVALID_OP.value,
                message=f"Error interno: {str(e)}"
            )

    async def get_order(self, order_id: str) -> Optional[OrderSummaryDTO]:
        order = await self.repository.get_by_id(order_id)
        return self._to_summary(order) if order else None

    async def get_all_orders(self) -> List[OrderSummaryDTO]:
        orders = await self.repository.get_all()
        return [self._to_summary(o) for o in orders]

    async def get_order_events(self, order_id: str) -> List[EventDTO]:
        order = await self.repository.get_by_id(order_id)
        if not order:
            return []

        return [EventDTO(
            order_id=order.order_id,
            event_type=evt.event_type,
            timestamp=evt.timestamp,
            metadata=evt.meta_data
        ) for evt in order.events]

    async def order_exists(self, order_id: str) -> bool:
        return await self.repository.exists(order_id)

    def _to_summary(self, order: RepairOrder) -> OrderSummaryDTO:
        subtotal = None
        if order.subtotal_estimated:
            subtotal = f"{order.subtotal_estimated.amount:.2f}"

        authorized = None
        if order.current_authorized_amount:
            authorized = f"{order.current_authorized_amount.amount:.2f}"

        real = f"{order.real_total.amount:.2f}" if order.real_total else None

        return OrderSummaryDTO(
            order_id=order.order_id,
            status=order.status.value,
            customer=order.customer,
            vehicle=order.vehicle,
            subtotal_estimated=subtotal,
            authorized_amount=authorized,
            real_total=real
        )
