from src.application.use_cases.base import BaseUseCase, UseCaseResult
from src.application.dtos.command_dto import CommandDTO
from src.domain.value_objects.money import Money


class ReauthorizeUseCase(BaseUseCase):
    async def execute(self, cmd: CommandDTO) -> UseCaseResult:
        order_id = cmd.get_string("order_id")
        order = await self.repository.get_by_id(order_id)

        if not order:
            return UseCaseResult.fail("REAUTHORIZE", order_id, "INVALID_OP",
                                      f"Orden {order_id} no encontrada")

        new_amount = cmd.get_decimal("new_authorized_amount")
        if new_amount is None:
            return UseCaseResult.fail("REAUTHORIZE", order_id, "INVALID_OP",
                                      "Falta nuevo monto autorizado")

        starting_events = len(order.events)

        order.reauthorize(
            new_amount=Money(new_amount),
            timestamp=cmd.timestamp
        )

        await self.repository.save(order)
        return UseCaseResult.ok(order_id, self._new_events(order, starting_events))
