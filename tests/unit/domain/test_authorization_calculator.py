from decimal import Decimal
import pytest
from src.domain.value_objects.money import Money
from src.domain.entities.service import Service
from src.domain.entities.component import Component
from src.domain.services.authorization_calculator import authorization_calculator


def test_calculate_with_single_service():
    svc = Service.create(
        "Oil change",
        Money("5000.00"),
        [Component.create("Oil filter", Money("500.00"))]
    )

    subtotal, authorized = authorization_calculator.calculate_from_services([
                                                                            svc])

    assert subtotal.amount == Decimal("5500.00")
    assert authorized.amount == Decimal("6380.00")


class TestMultipleServices:
    def test_two_services_calculation(self):
        svc1 = Service.create("Brake repair", Money("3000"), [])
        svc2 = Service.create("Alignment", Money("2000"), [])

        services = [svc1, svc2]
        subtotal, auth = authorization_calculator.calculate_from_services(
            services)

        assert subtotal.amount == Decimal("5000.00")
        assert auth.amount == Decimal("5800.00")

    def test_services_with_multiple_components(self):
        comp1 = Component.create("Brake pads", Money("1200"))
        comp2 = Component.create("Rotors", Money("1800"))

        svc = Service.create("Brake job", Money("4000"), [comp1, comp2])

        result_subtotal, result_auth = authorization_calculator.calculate_from_services([
                                                                                        svc])

        assert result_subtotal.amount == Decimal("7000.00")
        assert result_auth.amount == Decimal("8120.00")


def test_empty_services_list():
    subtotal, auth = authorization_calculator.calculate_from_services([])

    assert subtotal.is_zero()
    assert auth.is_zero()


def test_multiplier_is_116_percent():
    assert authorization_calculator.multiplier == Decimal("1.16")


class TestRealCostCalculation:

    def test_uses_real_cost_when_set(self):
        svc = Service.create("Work", Money("1000"), [])
        svc.set_labor_real_cost(Money("1500"))

        total = authorization_calculator.calculate_real_costs([svc])

        assert total.amount == Decimal("1500.00")

    def test_uses_estimated_when_no_real_cost(self):
        svc = Service.create("Work", Money("2000"), [])

        result = authorization_calculator.calculate_real_costs([svc])

        assert result.amount == Decimal("2000.00")

    def test_mixed_real_and_estimated(self):
        s1 = Service.create("Service A", Money("1000"), [])
        s1.set_labor_real_cost(Money("1200"))

        s2 = Service.create("Service B", Money("2000"), [])

        total = authorization_calculator.calculate_real_costs([s1, s2])

        assert total.amount == Decimal("3200.00")

    def test_includes_component_real_costs(self):
        comp = Component.create("Part", Money("500"))
        comp.set_real_cost(Money("600"))

        svc = Service.create("Work", Money("1000"), [comp])

        total = authorization_calculator.calculate_real_costs([svc])

        assert total.amount == Decimal("1600.00")


def test_complex_scenario():
    engine_comp1 = Component.create("Oil pump", Money("1500"))
    engine_comp2 = Component.create("Gasket kit", Money("800"))
    engine_svc = Service.create("Engine repair", Money("10000"), [
                                engine_comp1, engine_comp2])

    trans_comp = Component.create("Filter", Money("300"))
    trans_svc = Service.create(
        "Transmission service", Money("3000"), [trans_comp])

    services = [engine_svc, trans_svc]

    subtotal, authorized = authorization_calculator.calculate_from_services(
        services)

    assert subtotal.amount == Decimal("15600.00")
    assert authorized.amount == Decimal("18096.00")


def test_real_cost_calculation_with_all_real_values():
    comp = Component.create("Part A", Money("100"))
    comp.set_real_cost(Money("150"))

    svc = Service.create("Job", Money("1000"), [comp])
    svc.set_labor_real_cost(Money("1100"))

    total = authorization_calculator.calculate_real_costs([svc])

    assert total.amount == Decimal("1250.00")


def test_service_without_components():
    svc = Service.create("Diagnostic", Money("800"), [])

    subtotal, auth = authorization_calculator.calculate_from_services([svc])

    assert subtotal.amount == Decimal("800.00")
    assert auth.amount == Decimal("928.00")


def test_decimal_precision_maintained():
    svc = Service.create("Work", Money("100.55"), [
                         Component.create("Part", Money("50.33"))])

    subtotal, auth = authorization_calculator.calculate_from_services([svc])

    assert subtotal.amount == Decimal("150.88")
    assert auth.amount == Decimal("175.02")
