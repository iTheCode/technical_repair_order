from src.application.use_cases.base import BaseUseCase, UseCaseResult
from src.application.dtos.command_dto import CommandDTO


class SetInProgressUseCase(BaseUseCase):
    async def execute(self, cmd: CommandDTO) -> UseCaseResult:
        order_id = cmd.get_string("order_id")
        order = await self.repository.get_by_id(order_id)

        if not order:
            return UseCaseResult.fail(
                "SET_STATE_IN_PROGRESS",
                order_id,
                "INVALID_OP",
                f"Orden {order_id} no encontrada"
            )

        event_count_before = len(order.events)
        order.start_progress(timestamp=cmd.timestamp)
        await self.repository.save(order)

        new_events = self._new_events(order, event_count_before)
        return UseCaseResult.ok(order_id, new_events)
