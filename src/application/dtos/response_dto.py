from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Dict, Any
from decimal import Decimal


@dataclass
class OrderSummaryDTO:

    order_id: str
    status: str
    customer: str
    vehicle: str
    subtotal_estimated: Optional[str] = None
    authorized_amount: Optional[str] = None
    real_total: Optional[str] = None

    def model_dump(self):
        return {
            "order_id": self.order_id,
            "status": self.status,
            "customer": self.customer,
            "vehicle": self.vehicle,
            "subtotal_estimated": self.subtotal_estimated,
            "authorized_amount": self.authorized_amount,
            "real_total": self.real_total
        }


@dataclass
class EventDTO:
    order_id: str
    event_type: str
    timestamp: Optional[datetime] = None
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class ErrorDTO:
    op: str
    order_id: str
    code: str
    message: str


@dataclass
class ProcessingResultDTO:
    orders: List[OrderSummaryDTO] = field(default_factory=list)
    events: List[EventDTO] = field(default_factory=list)
    errors: List[ErrorDTO] = field(default_factory=list)

    def has_errors(self) -> bool:
        return len(self.errors) > 0
