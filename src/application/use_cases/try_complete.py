from src.application.use_cases.base import BaseUseCase, UseCaseResult
from src.application.dtos.command_dto import CommandDTO
from src.application.dtos.response_dto import ErrorDTO
from src.domain.exceptions.domain_exceptions import RequiresReauthException


class TryCompleteUseCase(BaseUseCase):
    async def execute(self, cmd: CommandDTO) -> UseCaseResult:
        order_id = cmd.get_string("order_id")
        order = await self.repository.get_by_id(order_id)

        if not order:
            return UseCaseResult.fail(
                "TRY_COMPLETE", order_id, "INVALID_OP",
                f"Orden {order_id} no encontrada"
            )

        events_at_start = len(order.events)

        try:
            order.try_complete(timestamp=cmd.timestamp)
            await self.repository.save(order)
            new_events = self._new_events(order, events_at_start)
            return UseCaseResult.ok(order_id, new_events)

        except RequiresReauthException as reauth_error:
            await self.repository.save(order)

            error_info = ErrorDTO(
                op="TRY_COMPLETE",
                order_id=order_id,
                code="REQUIRES_REAUTH",
                message=reauth_error.message
            )

            return UseCaseResult(
                order_id=order_id,
                events=self._new_events(order, events_at_start),
                error=error_info
            )
