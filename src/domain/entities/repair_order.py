from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

from src.domain.entities.service import Service
from src.domain.entities.authorization import Authorization
from src.domain.value_objects.money import Money
from src.domain.value_objects.event import DomainEvent
from src.domain.enums.event_type import EventType
from src.domain.enums.order_status import OrderStatus
from src.domain.exceptions.domain_exceptions import (
    NoServicesException,
    NotAllowedAfterAuthorizationException,
    SequenceErrorException,
    OrderCancelledException,
    RequiresReauthException,
    InvalidopException
)
from src.domain.services.authorization_calculator import authorization_calculator
from src.domain.services.cost_validator import cost_validator


@dataclass
class RepairOrder:
    order_id: str
    customer: str
    vehicle: str
    status: OrderStatus
    services: List[Service] = field(default_factory=list)
    authorizations: List[Authorization] = field(default_factory=list)
    events: List[DomainEvent] = field(default_factory=list)
    subtotal_estimated: Optional[Money] = None
    real_total: Optional[Money] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    @classmethod
    def create(cls, order_id: str, customer: str, vehicle: str, timestamp: datetime):
        if not all([order_id, customer, vehicle]):
            raise ValueError("Faltan datos obligatorios para crear la orden")

        order = cls(
            order_id=order_id.strip(),
            customer=customer.strip(),
            vehicle=vehicle.strip(),
            status=OrderStatus.CREATED,
            created_at=timestamp,
            updated_at=timestamp
        )

        order._add_event(EventType.CREATED, timestamp)
        return order

    @classmethod
    def reconstitute(cls, **kwargs):
        return cls(**kwargs)

    @property
    def current_auth(self) -> Optional[Authorization]:
        return self.authorizations[-1] if self.authorizations else None

    @property
    def current_authorized_amount(self) -> Optional[Money]:
        return self.current_auth.authorized_amount if self.current_auth else None

    def is_cancelled(self) -> bool:
        return self.status == OrderStatus.CANCELLED

    def add_service(self, service: Service, timestamp: datetime) -> None:
        if self.is_cancelled():
            raise OrderCancelledException(self.order_id)

        if self.status in [OrderStatus.AUTHORIZED, OrderStatus.IN_PROGRESS,
                           OrderStatus.WAITING_FOR_APPROVAL, OrderStatus.COMPLETED, OrderStatus.DELIVERED]:
            raise NotAllowedAfterAuthorizationException(
                self.order_id, "agregar servicios")

        self.services.append(service)
        self.updated_at = timestamp
        self._add_event(EventType.SERVICE_ADDED, timestamp, {
            "service_description": service.description,
            "estimated_cost": str(service.total_estimated_cost)
        })

    def get_service(self, index: int) -> Service:
        if index < 1 or index > len(self.services):
            raise InvalidopException(
                order_id=self.order_id,
                reason=f"Índice {index} fuera de rango (1-{len(self.services)})"
            )
        return self.services[index - 1]

    def set_diagnosed(self, timestamp: datetime) -> None:
        self._check_transition(OrderStatus.DIAGNOSED)
        self.status = OrderStatus.DIAGNOSED
        self.updated_at = timestamp
        self._add_event(EventType.DIAGNOSED, timestamp, {
                        "service_count": len(self.services)})

    def authorize(self, timestamp: datetime) -> None:
        self._check_transition(OrderStatus.AUTHORIZED)

        if not self.services:
            raise NoServicesException(self.order_id)

        subtotal, authorized_amount = authorization_calculator.calculate_from_services(
            self.services)
        self.subtotal_estimated = subtotal

        auth = Authorization.create_initial(
            authorized_amount=authorized_amount, timestamp=timestamp)
        self.authorizations.append(auth)

        self.status = OrderStatus.AUTHORIZED
        self.updated_at = timestamp
        self._add_event(EventType.AUTHORIZED, timestamp, {
            "subtotal": str(subtotal),
            "authorized_amount": str(authorized_amount),
            "version": auth.version
        })

    def start_progress(self, timestamp: datetime) -> None:
        self._check_transition(OrderStatus.IN_PROGRESS)
        self.status = OrderStatus.IN_PROGRESS
        self.updated_at = timestamp
        self._add_event(EventType.IN_PROGRESS, timestamp)

    def try_complete(self, timestamp: datetime) -> None:
        self._check_transition(OrderStatus.COMPLETED)

        real_total = authorization_calculator.calculate_real_costs(
            self.services)
        self.real_total = real_total

        validation = cost_validator.validate(
            real_total, self.current_authorized_amount)

        if validation.requires_reauthorization:
            self.status = OrderStatus.WAITING_FOR_APPROVAL
            self.updated_at = timestamp
            self._add_event(EventType.WAITING_FOR_APPROVAL, timestamp, {
                "real_total": str(real_total),
                "authorized_amount": str(self.current_authorized_amount),
                "limit": str(validation.limit),
                "excess": str(validation.excess_amount)
            })
            raise RequiresReauthException(
                order_id=self.order_id,
                real_total=str(real_total),
                authorized_amount=str(self.current_authorized_amount),
                limit=str(validation.limit)
            )

        self.status = OrderStatus.COMPLETED
        self.updated_at = timestamp
        self._add_event(EventType.COMPLETED, timestamp, {
            "real_total": str(real_total),
            "authorized_amount": str(self.current_authorized_amount)
        })

    def reauthorize(self, new_amount: Money, timestamp: datetime) -> None:
        if self.is_cancelled():
            raise OrderCancelledException(self.order_id)

        if self.status != OrderStatus.WAITING_FOR_APPROVAL:
            raise SequenceErrorException(
                self.order_id, self.status.value, "REAUTHORIZED")

        if self.real_total and new_amount < self.real_total:
            raise InvalidopException(
                self.order_id,
                f"El nuevo monto ({new_amount}) debe cubrir el costo real ({self.real_total})"
            )

        auth = Authorization.create_reauthorization(
            previous_version=self.current_auth.version,
            new_amount=new_amount,
            timestamp=timestamp
        )
        self.authorizations.append(auth)
        self.status = OrderStatus.AUTHORIZED
        self.updated_at = timestamp
        self._add_event(EventType.REAUTHORIZED, timestamp, {
            "new_authorized_amount": str(new_amount),
            "version": auth.version
        })

    def deliver(self, timestamp: datetime) -> None:
        self._check_transition(OrderStatus.DELIVERED)
        self.status = OrderStatus.DELIVERED
        self.updated_at = timestamp
        self._add_event(EventType.DELIVERED, timestamp)

    def cancel(self, reason: str, timestamp: datetime) -> None:
        if self.is_cancelled():
            raise OrderCancelledException(self.order_id)
        if self.status == OrderStatus.DELIVERED:
            raise SequenceErrorException(
                self.order_id, self.status.value, OrderStatus.CANCELLED.value)

        self.status = OrderStatus.CANCELLED
        self.updated_at = timestamp
        self._add_event(EventType.CANCELLED, timestamp, {"reason": reason})

    def set_service_real_cost(self, service_index: int, real_cost: Money,
                              is_completed: bool, timestamp: datetime) -> None:
        if self.is_cancelled():
            raise OrderCancelledException(self.order_id)

        if self.status not in [OrderStatus.IN_PROGRESS, OrderStatus.WAITING_FOR_APPROVAL]:
            raise SequenceErrorException(
                self.order_id, self.status.value, "SET_REAL_COST")

        service = self.get_service(service_index)
        service.set_labor_real_cost(real_cost)

        if is_completed:
            service.mark_as_completed()

        self.updated_at = timestamp
        self._add_event(EventType.REAL_COST_SET, timestamp, {
            "service_index": service_index,
            "real_cost": str(real_cost),
            "is_completed": is_completed
        })

    def set_component_real_cost(self, service_index: int, component_index: int,
                                real_cost: Money, timestamp: datetime) -> None:
        if self.is_cancelled():
            raise OrderCancelledException(self.order_id)

        if self.status not in [OrderStatus.IN_PROGRESS, OrderStatus.WAITING_FOR_APPROVAL]:
            raise SequenceErrorException(
                self.order_id, self.status.value, "SET_REAL_COST")

        service = self.get_service(service_index)
        service.set_component_real_cost(component_index, real_cost)
        self.updated_at = timestamp
        self._add_event(EventType.REAL_COST_SET, timestamp, {
            "service_index": service_index,
            "component_index": component_index,
            "real_cost": str(real_cost)
        })

    def _check_transition(self, target: OrderStatus) -> None:
        if self.is_cancelled():
            raise OrderCancelledException(self.order_id)

        transitions = {
            OrderStatus.CREATED: [OrderStatus.DIAGNOSED, OrderStatus.CANCELLED],
            OrderStatus.DIAGNOSED: [OrderStatus.AUTHORIZED, OrderStatus.CANCELLED],
            OrderStatus.AUTHORIZED: [OrderStatus.IN_PROGRESS, OrderStatus.CANCELLED],
            OrderStatus.IN_PROGRESS: [OrderStatus.COMPLETED, OrderStatus.WAITING_FOR_APPROVAL, OrderStatus.CANCELLED],
            OrderStatus.WAITING_FOR_APPROVAL: [OrderStatus.AUTHORIZED, OrderStatus.CANCELLED],
            OrderStatus.COMPLETED: [OrderStatus.DELIVERED, OrderStatus.CANCELLED],
            OrderStatus.DELIVERED: [],
            OrderStatus.CANCELLED: [],
        }

        allowed = transitions.get(self.status, [])
        if target not in allowed:
            raise SequenceErrorException(
                self.order_id, self.status.value, target.value)

    def _add_event(self, event_type: str, timestamp: datetime, meta_data: dict = None) -> None:
        event = DomainEvent(
            event_type=event_type,
            timestamp=timestamp,
            meta_data=meta_data or {}
        )
        self.events.append(event)

    def clear_events(self) -> None:
        self.events.clear()
