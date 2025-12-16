from src.application.use_cases.base import BaseUseCase, UseCaseResult
from src.application.dtos.command_dto import CommandDTO


class SetDiagnosedUseCase(BaseUseCase):
    async def execute(self, cmd: CommandDTO) -> UseCaseResult:
        order_id = cmd.get_string("order_id")
        order = await self.repository.get_by_id(order_id)

        if not order:
            return UseCaseResult.fail(
                "SET_STATE_DIAGNOSED", order_id, "INVALID_OP",
                f"Orden {order_id} no encontrada"
            )

        events_before = len(order.events)
        order.set_diagnosed(timestamp=cmd.timestamp)
        await self.repository.save(order)

        return UseCaseResult.ok(order_id, self._new_events(order, events_before))
