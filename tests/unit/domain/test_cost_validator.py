from decimal import Decimal
from src.domain.value_objects.money import Money
from src.domain.services.cost_validator import cost_validator, CostValidationResult


class TestCostValidation:
    def test_within_limit_no_reauth_needed(self):
        authorized = Money("10000.00")
        real_cost = Money("10500.00")

        result = cost_validator.validate(real_cost, authorized)

        assert not result.requires_reauthorization
        assert result.excess_amount is None
        assert result.limit.amount == Decimal("11000.00")

    def test_exactly_at_limit(self):
        auth_amount = Money("13340.00")
        real = Money("14674.00")

        validation = cost_validator.validate(real, auth_amount)

        assert not validation.requires_reauthorization
        assert validation.excess_amount is None

    def test_exceeds_limit_requires_reauth(self):
        authorized = Money("10000.00")
        real_total = Money("11500.00")

        result = cost_validator.validate(real_total, authorized)

        assert result.requires_reauthorization
        assert result.excess_amount is not None
        assert result.excess_amount.amount == Decimal("500.00")


def test_limit_factor_is_110_percent():
    assert cost_validator.LIMIT_FACTOR == Decimal("1.10")


def test_validation_result_properties():
    auth = Money("5000.00")
    real = Money("5500.00")

    result = cost_validator.validate(real, auth)

    assert result.authorized_amount.amount == Decimal("5000.00")
    assert result.real_total.amount == Decimal("5500.00")
    assert result.limit.amount == Decimal("5500.00")


def test_real_cost_lower_than_authorized():
    auth = Money("10000.00")
    real = Money("8000.00")

    result = cost_validator.validate(real, auth)

    assert not result.requires_reauthorization
    assert result.excess_amount is None


def test_scenario_engine_repair():
    authorized = Money("13340.00")

    real_ok = Money("14000.00")
    result1 = cost_validator.validate(real_ok, authorized)
    assert not result1.requires_reauthorization

    real_exceed = Money("15000.00")
    result2 = cost_validator.validate(real_exceed, authorized)
    assert result2.requires_reauthorization
    assert result2.excess_amount.amount == Decimal("326.00")


def test_very_small_amounts():
    auth = Money("10.00")
    real = Money("11.50")

    result = cost_validator.validate(real, auth)

    assert result.requires_reauthorization
    assert result.excess_amount.amount == Decimal("0.50")


def test_very_large_amounts():
    auth = Money("100000.00")
    real = Money("110000.00")

    result = cost_validator.validate(real, auth)

    assert not result.requires_reauthorization


def test_validation_result_immutability():
    auth = Money("1000.00")
    real = Money("1200.00")

    result = cost_validator.validate(real, auth)

    import pytest
    with pytest.raises(Exception):
        result.excess_amount = Money("500.00")
