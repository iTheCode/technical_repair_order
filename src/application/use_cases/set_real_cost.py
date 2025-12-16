from src.application.use_cases.base import BaseUseCase, UseCaseResult
from src.application.dtos.command_dto import CommandDTO
from src.domain.value_objects.money import Money


class SetRealCostUseCase(BaseUseCase):

    async def execute(self, cmd: CommandDTO) -> UseCaseResult:
        order_id = cmd.get_string("order_id")
        order = await self.repository.get_by_id(order_id)

        if not order:
            return UseCaseResult.fail("SET_REAL_COST", order_id, "INVALID_OP",
                                      f"Orden {order_id} no encontrada")

        service_index = cmd.get_int("service_index")
        real_cost = cmd.get_decimal("real_cost")

        if service_index is None or real_cost is None:
            return UseCaseResult.fail("SET_REAL_COST", order_id, "INVALID_OP",
                                      "Faltan service_index o real_cost")

        num_events = len(order.events)
        component_index = cmd.get_int("component_index")
        cost = Money(real_cost)

        if component_index is not None:
            order.set_component_real_cost(
                service_index, component_index, cost, cmd.timestamp
            )
        else:
            completed = cmd.get_bool("completed", default=False)
            order.set_service_real_cost(
                service_index, cost, completed, cmd.timestamp
            )

        await self.repository.save(order)
        return UseCaseResult.ok(order_id, self._new_events(order, num_events))
