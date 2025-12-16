from typing import List, Any, Union
from pydantic import BaseModel, field_validator
from src.domain.enums.operation_type import OperationType
from decimal import Decimal
from datetime import datetime


class Component(BaseModel):
    description: str
    estimated_cost: Decimal


class Service(BaseModel):
    description: str
    labor_estimated_cost: Decimal
    components: List[Component] = []


class CreateOrderData(BaseModel):
    order_id: str
    customer: str
    vehicle: str
    service: Service | None = None


class AddServiceData(BaseModel):
    order_id: str
    service: Service


class OrderIdData(BaseModel):
    order_id: str


class SetRealCostData(BaseModel):
    order_id: str
    service_index: int
    real_cost: Decimal
    completed: bool = False


class Command(BaseModel):
    op: OperationType
    ts: datetime
    data: Union[CreateOrderData, AddServiceData,
                OrderIdData, SetRealCostData, dict]


class CommandRequest(BaseModel):
    commands: List[Command]
