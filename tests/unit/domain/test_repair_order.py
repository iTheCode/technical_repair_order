import pytest
from datetime import datetime
from decimal import Decimal

from src.domain.entities.repair_order import RepairOrder
from src.domain.entities.service import Service
from src.domain.entities.component import Component
from src.domain.value_objects.money import Money
from src.domain.enums.order_status import OrderStatus
from src.domain.exceptions.domain_exceptions import (
    NoServicesException,
    NotAllowedAfterAuthorizationException,
    SequenceErrorException,
    OrderCancelledException,
    RequiresReauthException
)


# Helpers
def make_timestamp(hour=10, minute=0):
    return datetime(2025, 3, 1, hour, minute, 0)


def create_simple_service(description="Oil change", labor="5000.00", comp_cost="1000.00"):
    comp = Component.create(
        description="Oil filter",
        estimated_cost=Money(comp_cost)
    )
    return Service.create(
        description=description,
        labor_estimated_cost=Money(labor),
        components=[comp]
    )

# Caso 1: Flujo completo normal


def test_complete_happy_path_flow():
    ts = make_timestamp(9, 0)

    order = RepairOrder.create("R999", "ACME Corp", "ABC-123", ts)
    assert order.status == OrderStatus.CREATED

    service = Service.create(
        "Engine tune-up",
        Money("8000.00"),
        [Component.create("Spark plugs", Money("500.00"))]
    )
    order.add_service(service, make_timestamp(9, 10))

    order.set_diagnosed(make_timestamp(9, 20))
    assert order.status == OrderStatus.DIAGNOSED

    order.authorize(make_timestamp(9, 30))
    assert order.status == OrderStatus.AUTHORIZED

    order.start_progress(make_timestamp(9, 40))
    assert order.status == OrderStatus.IN_PROGRESS

    order.set_service_real_cost(
        1, Money("8200.00"), True, make_timestamp(9, 50))

    order.try_complete(make_timestamp(10, 0))
    assert order.status == OrderStatus.COMPLETED
    assert order.real_total.amount == Decimal("8200.00")
    order.deliver(make_timestamp(10, 10))
    assert order.status == OrderStatus.DELIVERED

    assert len(order.events) > 0
    assert not order.is_cancelled()


def test_get_service_by_index():
    order = RepairOrder.create("R200", "Test", "VEH", make_timestamp())
    svc1 = create_simple_service("Service 1")
    svc2 = create_simple_service("Service 2")

    order.add_service(svc1, make_timestamp(10, 5))
    order.add_service(svc2, make_timestamp(10, 10))

    retrieved = order.get_service(1)
    assert retrieved.description == "Service 1"

    retrieved2 = order.get_service(2)
    assert retrieved2.description == "Service 2"


def test_get_service_invalid_index():
    order = RepairOrder.create("R201", "Test", "VEH", make_timestamp())
    order.add_service(create_simple_service(), make_timestamp(10, 5))

    from src.domain.exceptions.domain_exceptions import InvalidopException

    with pytest.raises(InvalidopException):
        order.get_service(0)

    with pytest.raises(InvalidopException):
        order.get_service(5)


def test_current_auth_property():
    order = RepairOrder.create("R300", "Client", "VEH", make_timestamp())
    order.add_service(create_simple_service(), make_timestamp(10, 5))
    order.set_diagnosed(make_timestamp(10, 10))

    assert order.current_auth is None

    order.authorize(make_timestamp(10, 15))
    assert order.current_auth.version == 1

    order.start_progress(make_timestamp(10, 20))
    order.set_service_real_cost(
        1, Money("20000"), True, make_timestamp(10, 25))
    try:
        order.try_complete(make_timestamp(10, 30))
    except RequiresReauthException:
        pass

    order.reauthorize(Money("25000"), make_timestamp(10, 35))
    assert order.current_auth.version == 2


# Caso 2: Excede 110%
class TestExceedAuthorizationLimit:

    def test_requires_reauthorization_when_exceeds_limit(self):
        order = RepairOrder.create("R070", "ACME", "VEH-70", make_timestamp())

        svc = Service.create("Work", Money("10000"), [
                             Component.create("Part", Money("1500"))])
        order.add_service(svc, make_timestamp(10, 5))
        order.set_diagnosed(make_timestamp(10, 10))
        order.authorize(make_timestamp(10, 15))

        order.start_progress(make_timestamp(10, 20))

        order.set_service_real_cost(
            1, Money("15000.00"), True, make_timestamp(10, 25))

        with pytest.raises(RequiresReauthException) as exc:
            order.try_complete(make_timestamp(10, 30))

        assert order.status == OrderStatus.WAITING_FOR_APPROVAL
        assert "excede" in str(exc.value).lower()

    def test_state_changes_to_waiting_on_exceed(self):
        order = RepairOrder.create("R071", "Client", "CAR", make_timestamp())
        svc = create_simple_service("Job", "10000", "1500")
        order.add_service(svc, make_timestamp(10, 5))
        order.set_diagnosed(make_timestamp(10, 10))
        order.authorize(make_timestamp(10, 15))
        order.start_progress(make_timestamp(10, 20))

        order.set_service_real_cost(
            1, Money("20000.00"), True, make_timestamp(10, 25))

        try:
            order.try_complete(make_timestamp(10, 30))
        except RequiresReauthException:
            pass

        assert order.status == OrderStatus.WAITING_FOR_APPROVAL
        assert order.real_total.amount == Decimal("20000.00")

# Caso 3: Exactamente 110%


def test_complete_at_exact_limit():
    order = RepairOrder.create("R060", "Customer", "VEH", make_timestamp())

    svc = Service.create("Repair", Money("10000"), [
                         Component.create("Part", Money("1500"))])
    order.add_service(svc, make_timestamp(10, 5))
    order.set_diagnosed(make_timestamp(10, 10))
    order.authorize(make_timestamp(10, 15))

    order.start_progress(make_timestamp(10, 20))
    order.set_service_real_cost(
        1, Money("13174.00"), True, make_timestamp(10, 25))
    order.try_complete(make_timestamp(10, 30))

    assert order.status == OrderStatus.COMPLETED
    assert order.real_total.amount == Decimal("13174.00")


# Caso 4: Re-autorización
def test_reauthorization_flow():
    order = RepairOrder.create("R080", "Customer", "VEH-80", make_timestamp())

    svc = Service.create("Big job", Money("10000"), [
                         Component.create("Expensive part", Money("1500"))])
    order.add_service(svc, make_timestamp(10, 5))
    order.set_diagnosed(make_timestamp(10, 10))
    order.authorize(make_timestamp(10, 15))

    order.start_progress(make_timestamp(10, 20))
    order.set_service_real_cost(
        1, Money("16000.00"), True, make_timestamp(10, 25))

    try:
        order.try_complete(make_timestamp(10, 30))
    except RequiresReauthException:
        pass

    assert order.status == OrderStatus.WAITING_FOR_APPROVAL

    order.reauthorize(Money("18000.00"), make_timestamp(10, 35))

    assert order.status == OrderStatus.AUTHORIZED
    assert len(order.authorizations) == 2
    assert order.current_auth.version == 2
    assert order.current_authorized_amount.amount == Decimal("18000.00")

    order.start_progress(make_timestamp(10, 37))

    order.try_complete(make_timestamp(10, 40))
    assert order.status == OrderStatus.COMPLETED


def test_reauthorization_must_cover_real_cost():
    order = RepairOrder.create("R081", "Test", "VEH", make_timestamp())
    svc = create_simple_service("Work", "10000", "1500")
    order.add_service(svc, make_timestamp(10, 5))
    order.set_diagnosed(make_timestamp(10, 10))
    order.authorize(make_timestamp(10, 15))
    order.start_progress(make_timestamp(10, 20))
    order.set_service_real_cost(
        1, Money("16000.00"), True, make_timestamp(10, 25))

    try:
        order.try_complete(make_timestamp(10, 30))
    except RequiresReauthException:
        pass

    from src.domain.exceptions.domain_exceptions import InvalidopException

    with pytest.raises(InvalidopException):
        order.reauthorize(Money("15000.00"), make_timestamp(10, 35))


# Caso 5: Iniciar sin autorización
def test_sequence_error_skip_authorization():
    order = RepairOrder.create("R030", "Customer", "VEH", make_timestamp())
    order.add_service(create_simple_service(), make_timestamp(10, 5))
    order.set_diagnosed(make_timestamp(10, 10))

    # Intentar iniciar progreso sin autorizar
    with pytest.raises(SequenceErrorException) as exc:
        order.start_progress(make_timestamp(10, 15))

    assert "DIAGNOSED" in str(exc.value)
    assert "IN_PROGRESS" in str(exc.value)

# Caso 6: Modificar tras autorización


class TestModificationsAfterAuthorization:

    def test_cannot_add_service_after_authorization(self):
        order = RepairOrder.create(
            "R020", "Customer", "VEH-20", make_timestamp())
        svc = create_simple_service()
        order.add_service(svc, make_timestamp(10, 5))
        order.set_diagnosed(make_timestamp(10, 10))
        order.authorize(make_timestamp(10, 15))

        another_service = create_simple_service("Brake repair", "8000", "2000")

        with pytest.raises(NotAllowedAfterAuthorizationException):
            order.add_service(another_service, make_timestamp(10, 20))

        assert len(order.services) == 1

    def test_cannot_modify_in_progress_order(self):
        order = RepairOrder.create("R021", "Test", "CAR", make_timestamp())
        order.add_service(create_simple_service(), make_timestamp(10, 5))
        order.set_diagnosed(make_timestamp(10, 10))
        order.authorize(make_timestamp(10, 15))
        order.start_progress(make_timestamp(10, 20))

        with pytest.raises(NotAllowedAfterAuthorizationException):
            order.add_service(create_simple_service(), make_timestamp(10, 25))

# Caso 7: Cancelar orden


class TestOrderCancellation:

    def test_can_cancel_created_order(self):
        order = RepairOrder.create("R090", "Client", "VEH", make_timestamp())

        order.cancel("Customer changed mind", make_timestamp(10, 30))

        assert order.status == OrderStatus.CANCELLED
        assert order.is_cancelled()

    def test_can_cancel_in_progress_order(self):
        order = RepairOrder.create("R091", "Test", "CAR", make_timestamp())
        order.add_service(create_simple_service(), make_timestamp(10, 5))
        order.set_diagnosed(make_timestamp(10, 10))
        order.authorize(make_timestamp(10, 15))
        order.start_progress(make_timestamp(10, 20))

        order.cancel("Parts not available", make_timestamp(10, 25))

        assert order.status == OrderStatus.CANCELLED

    def test_cannot_cancel_delivered_order(self):
        order = RepairOrder.create("R092", "Client", "VEH", make_timestamp())
        order.add_service(create_simple_service(), make_timestamp(10, 5))
        order.set_diagnosed(make_timestamp(10, 10))
        order.authorize(make_timestamp(10, 15))
        order.start_progress(make_timestamp(10, 20))
        order.set_service_real_cost(
            1, Money("5000"), True, make_timestamp(10, 25))
        order.try_complete(make_timestamp(10, 30))
        order.deliver(make_timestamp(10, 35))

        with pytest.raises(SequenceErrorException):
            order.cancel("Too late", make_timestamp(10, 40))

    def test_cannot_operate_on_cancelled_order(self):
        order = RepairOrder.create("R093", "Client", "VEH", make_timestamp())
        order.cancel("Test", make_timestamp(10, 5))

        with pytest.raises(OrderCancelledException):
            order.add_service(create_simple_service(), make_timestamp(10, 10))


def test_set_component_real_cost():
    order = RepairOrder.create("R100", "Client", "VEH", make_timestamp())

    comp1 = Component.create("Part A", Money("1000"))
    comp2 = Component.create("Part B", Money("1500"))
    svc = Service.create("Work", Money("5000"), [comp1, comp2])

    order.add_service(svc, make_timestamp(10, 5))
    order.set_diagnosed(make_timestamp(10, 10))
    order.authorize(make_timestamp(10, 15))
    order.start_progress(make_timestamp(10, 20))

    order.set_component_real_cost(1, 2, Money("1800"), make_timestamp(10, 25))

    assert order.services[0].components[1].real_cost.amount == Decimal(
        "1800.00")


# Caso 8: Sin servicios
class TestAuthorizationWithoutServices:

    def test_authorize_empty_order_fails(self):
        order = RepairOrder.create(
            "R100", "Client", "VEH-001", make_timestamp())
        order.set_diagnosed(make_timestamp(10, 15))

        with pytest.raises(NoServicesException) as exc:
            order.authorize(make_timestamp(10, 30))

        assert "sin servicios" in str(exc.value)
        assert order.status == OrderStatus.DIAGNOSED


def test_add_service_to_order():
    order = RepairOrder.create("R010", "Client X", "CAR-123", make_timestamp())
    service = create_simple_service()

    order.add_service(service, make_timestamp(10, 15))

    assert len(order.services) == 1
    assert order.services[0].description == "Oil change"


def test_authorization_calculates_amounts():
    order = RepairOrder.create("R050", "Client", "VEH", make_timestamp())

    service = Service.create(
        "Engine repair",
        Money("10000.00"),
        [Component.create("Oil pump", Money("1500.00"))]
    )
    order.add_service(service, make_timestamp(10, 5))
    order.set_diagnosed(make_timestamp(10, 10))

    order.authorize(make_timestamp(10, 15))

    assert order.subtotal_estimated.amount == Decimal("11500.00")
    assert order.current_authorized_amount.amount == Decimal("13340.00")
