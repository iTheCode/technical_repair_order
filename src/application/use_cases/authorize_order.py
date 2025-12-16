from src.application.use_cases.base import BaseUseCase, UseCaseResult
from src.application.dtos.command_dto import CommandDTO


class AuthorizeOrderUseCase(BaseUseCase):
    async def execute(self, cmd: CommandDTO) -> UseCaseResult:
        order_id = cmd.get_string("order_id")
        order = await self.repository.get_by_id(order_id)

        if not order:
            return UseCaseResult.fail("AUTHORIZE", order_id, "INVALID_OP",
                                      f"Orden {order_id} no encontrada")

        count_before = len(order.events)
        order.authorize(timestamp=cmd.timestamp)
        await self.repository.save(order)

        return UseCaseResult.ok(order_id, self._new_events(order, count_before))
