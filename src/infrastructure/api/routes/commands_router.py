from fastapi import APIRouter, status, Depends, HTTPException
from src.application.handlers.command_handler import CommandHandler
from src.infrastructure.api.dependencies import get_command_handler
from src.infrastructure.api.schemas.request_schemas import CommandRequest
from src.infrastructure.api.schemas.response_schemas import CommandResult
from src.infrastructure.persistence.mappers.scheme import schema_to_dto, result_to_response

router = APIRouter()


@router.post("/commands", response_model=CommandResult, status_code=status.HTTP_200_OK)
async def process_commands(req: CommandRequest, handler: CommandHandler = Depends(get_command_handler)) -> CommandResult:
    try:
        dtos = [schema_to_dto(cmd) for cmd in req.commands]
        result = await handler.process_batch(dtos)
        return result_to_response(result)
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=str(e))
