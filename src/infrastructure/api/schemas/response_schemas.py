from decimal import Decimal
from pydantic import BaseModel
from typing import List, Optional
from src.domain.enums.operation_type import OperationType
from src.domain.enums.error_code import ErrorCode
from src.domain.enums.order_status import OrderStatus
from src.domain.enums.event_type import EventType


class Order(BaseModel):
    order_id: str
    status: OrderStatus
    customer: str
    vehicle: str
    subtotal_estimated: Optional[str] = None
    authorized_amount: Optional[str] = None
    real_total: Optional[str] = None


class DomainEvent(BaseModel):
    order_id: str
    type: EventType


class CommandError(BaseModel):
    op: OperationType
    order_id: str
    code: ErrorCode
    message: str


class CommandResult(BaseModel):
    orders: List[Order]
    events: List[DomainEvent]
    errors: List[CommandError]
