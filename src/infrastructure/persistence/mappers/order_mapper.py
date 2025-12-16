from src.domain.entities.repair_order import RepairOrder
from src.domain.entities.service import Service
from src.domain.entities.component import Component
from src.domain.entities.authorization import Authorization
from src.domain.value_objects.money import Money
from src.domain.value_objects.event import DomainEvent
from src.domain.enums.order_status import OrderStatus

from src.infrastructure.persistence.models.repair_order_model import RepairOrderModel
from src.infrastructure.persistence.models.service_model import ServiceModel
from src.infrastructure.persistence.models.component_model import ComponentModel
from src.infrastructure.persistence.models.authorization_model import AuthorizationModel
from src.infrastructure.persistence.models.event_model import DomainEventModel


class OrderMapper:
    def get_model(self, order: RepairOrder) -> RepairOrderModel:
        model = RepairOrderModel(
            order_id=order.order_id,
            customer=order.customer,
            vehicle=order.vehicle,
            status=order.status.value,
            subtotal_estimated=order.subtotal_estimated.amount if order.subtotal_estimated else None,
            real_total=order.real_total.amount if order.real_total else None,
            created_at=order.created_at,
            updated_at=order.updated_at
        )

        model.services = [self.get_service_model(
            svc, idx) for idx, svc in enumerate(order.services, 1)]
        model.authorizations = [self.get_auth_model(
            auth) for auth in order.authorizations]
        model.events = [self.get_event_model(
            evt, order.order_id) for evt in order.events]

        return model

    def get_service_model(self, service: Service, index: int) -> ServiceModel:
        model = ServiceModel(
            service_index=index,
            description=service.description,
            labor_estimated_cost=service.labor_estimated_cost.amount,
            labor_real_cost=service.labor_real_cost.amount if service.labor_real_cost else None,
            is_completed=service.is_completed
        )
        model.components = [self.get_component_model(
            c, i) for i, c in enumerate(service.components, 1)]
        return model

    def get_component_model(self, comp: Component, index: int) -> ComponentModel:
        return ComponentModel(
            component_index=index,
            description=comp.description,
            estimated_cost=comp.estimated_cost.amount,
            real_cost=comp.real_cost.amount if comp.real_cost else None
        )

    def get_auth_model(self, auth: Authorization) -> AuthorizationModel:
        return AuthorizationModel(
            version=auth.version,
            authorized_amount=auth.authorized_amount.amount,
            authorized_at=auth.authorized_at
        )

    def get_event_model(self, event: DomainEvent, order_id: str) -> DomainEventModel:
        return DomainEventModel(
            event_id=event.event_id,
            order_id=order_id,
            event_type=event.event_type,
            timestamp=event.timestamp,
            meta_data=event.meta_data
        )

    def get_repair_domain(self, model: RepairOrderModel) -> RepairOrder:
        return RepairOrder.reconstitute(
            order_id=model.order_id,
            customer=model.customer,
            vehicle=model.vehicle,
            status=OrderStatus(model.status),
            services=[self.get_service_domain(s) for s in sorted(
                model.services, key=lambda x: x.service_index)],
            authorizations=[self.get_auth_domain(a) for a in sorted(
                model.authorizations, key=lambda x: x.version)],
            events=[self.get_event_domain(e) for e in sorted(
                model.events, key=lambda x: x.timestamp)],
            subtotal_estimated=Money(
                model.subtotal_estimated) if model.subtotal_estimated else None,
            real_total=Money(model.real_total) if model.real_total else None,
            created_at=model.created_at,
            updated_at=model.updated_at
        )

    def get_service_domain(self, m: ServiceModel) -> Service:
        return Service.reconstitute(
            description=m.description,
            labor_estimated_cost=Money(m.labor_estimated_cost),
            labor_real_cost=Money(
                m.labor_real_cost) if m.labor_real_cost else None,
            components=[self.get_component_domain(c) for c in sorted(
                m.components, key=lambda x: x.component_index)],
            is_completed=m.is_completed
        )

    def get_component_domain(self, m: ComponentModel) -> Component:
        return Component.reconstitute(
            description=m.description,
            estimated_cost=Money(m.estimated_cost),
            real_cost=Money(m.real_cost) if m.real_cost else None
        )

    def get_auth_domain(self, m: AuthorizationModel) -> Authorization:
        return Authorization(
            version=m.version,
            authorized_amount=Money(m.authorized_amount),
            authorized_at=m.authorized_at
        )

    def get_event_domain(self, m: DomainEventModel) -> DomainEvent:
        return DomainEvent(
            event_id=m.event_id,
            event_type=m.event_type,
            timestamp=m.timestamp,
            meta_data=m.meta_data or {}
        )

    def update_model(self, model: RepairOrderModel, order: RepairOrder) -> RepairOrderModel:
        model.status = order.status.value
        model.subtotal_estimated = order.subtotal_estimated.amount if order.subtotal_estimated else None
        model.real_total = order.real_total.amount if order.real_total else None
        model.updated_at = order.updated_at

        model.services.clear()
        model.services.extend([self.get_service_model(s, i)
                              for i, s in enumerate(order.services, 1)])

        existing_versions = {a.version for a in model.authorizations}
        for auth in order.authorizations:
            if auth.version not in existing_versions:
                model.authorizations.append(self.get_auth_model(auth))

        new_events = order.events[len(model.events):]
        model.events.extend([self.get_event_model(
            e, order.order_id) for e in new_events])

        return model
