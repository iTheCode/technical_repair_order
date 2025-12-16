from src.application.use_cases.base import BaseUseCase, UseCaseResult
from src.application.dtos.command_dto import CommandDTO
from src.domain.entities.repair_order import RepairOrder


class CreateOrderUseCase(BaseUseCase):
    async def execute(self, cmd: CommandDTO) -> UseCaseResult:
        order_id = cmd.get_string("order_id")

        existing_order = await self.repository.get_by_id(order_id)
        if existing_order:
            return UseCaseResult.fail(
                "CREATE_ORDER", order_id, "INVALID_OP",
                f"Ya existe orden {order_id}"
            )

        order = RepairOrder.create(
            order_id=order_id,
            customer=cmd.get_string("customer"),
            vehicle=cmd.get_string("vehicle"),
            timestamp=cmd.timestamp
        )

        await self.repository.save(order)
        return UseCaseResult.ok(order_id, self._map_events(order))
