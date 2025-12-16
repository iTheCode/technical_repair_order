from src.application.dtos.command_dto import CommandDTO
from src.application.dtos.response_dto import ProcessingResultDTO, OrderSummaryDTO, EventDTO, ErrorDTO
from src.infrastructure.api.schemas.response_schemas import CommandResult, Order, DomainEvent, CommandError
from src.infrastructure.api.schemas.request_schemas import Command


def schema_to_dto(cmd: Command) -> CommandDTO:
    data_dict = cmd.data.model_dump(exclude_none=True) if hasattr(
        cmd.data, 'model_dump') else cmd.data

    if hasattr(cmd.data, 'service') and cmd.data.service:
        data_dict["service"] = {
            "description": cmd.data.service.description,
            "labor_estimated_cost": cmd.data.service.labor_estimated_cost,
            "components": [
                {"description": c.description, "estimated_cost": c.estimated_cost}
                for c in cmd.data.service.components
            ]
        }

    return CommandDTO(op=cmd.op, timestamp=cmd.ts, data=data_dict)


def result_to_response(result: ProcessingResultDTO) -> CommandResult:
    return CommandResult(
        orders=[Order(**dto.model_dump()) for dto in result.orders],
        events=[DomainEvent(order_id=e.order_id, type=e.event_type)
                for e in result.events],
        errors=[CommandError(op=e.op, order_id=e.order_id, code=e.code, message=e.message)
                for e in result.errors]
    )
