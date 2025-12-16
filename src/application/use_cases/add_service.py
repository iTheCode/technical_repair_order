from src.application.use_cases.base import BaseUseCase, UseCaseResult
from src.application.dtos.command_dto import CommandDTO
from src.domain.entities.service import Service
from src.domain.entities.component import Component
from src.domain.value_objects.money import Money


class AddServiceUseCase(BaseUseCase):
    async def execute(self, cmd: CommandDTO) -> UseCaseResult:
        order_id = cmd.get_string("order_id")
        order = await self.repository.get_by_id(order_id)

        if not order:
            return UseCaseResult.fail("ADD_SERVICE", order_id, "INVALID_OP",
                                      f"Orden {order_id} no encontrada")

        service_data = cmd.get_service_data()
        if not service_data:
            return UseCaseResult.fail("ADD_SERVICE", order_id, "INVALID_OP",
                                      "Faltan datos del servicio")

        components = [
            Component.create(c.description, Money(c.estimated_cost))
            for c in service_data.components
        ]

        service = Service.create(
            description=service_data.description,
            labor_estimated_cost=Money(service_data.labor_estimated_cost),
            components=components
        )

        event_idx = len(order.events)
        order.add_service(service, timestamp=cmd.timestamp)
        await self.repository.save(order)

        return UseCaseResult.ok(order_id, self._new_events(order, event_idx))
