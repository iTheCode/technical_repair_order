from src.application.use_cases.base import BaseUseCase, UseCaseResult
from src.application.dtos.command_dto import CommandDTO


class CancelOrderUseCase(BaseUseCase):
    async def execute(self, cmd: CommandDTO) -> UseCaseResult:
        order_id = cmd.get_string("order_id")
        order = await self.repository.get_by_id(order_id)

        if not order:
            return UseCaseResult.fail("CANCEL", order_id, "INVALID_OP",
                                      f"Orden {order_id} no encontrada")

        reason = cmd.get_string("reason") if cmd.get_string("reason") else "No especificado"

        initial_event_count = len(order.events)
        order.cancel(reason=reason, timestamp=cmd.timestamp)
        await self.repository.save(order)

        return UseCaseResult.ok(order_id, self._new_events(order, initial_event_count))
