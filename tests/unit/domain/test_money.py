from decimal import Decimal
import pytest
from src.domain.value_objects.money import Money


class TestMoneyBasics:
    def test_create_money_from_decimal(self):
        m = Money(Decimal("100.50"))
        assert m.amount == Decimal("100.50")

    def test_create_from_string(self):
        money = Money("99.99")
        assert money.amount == Decimal("99.99")

    def test_create_from_int(self):
        m = Money(50)
        assert m.amount == Decimal("50.00")


def test_money_addition():
    a = Money(Decimal("100.00"))
    b = Money(Decimal("50.50"))
    result = a + b

    assert result.amount == Decimal("150.50")
    assert isinstance(result, Money)


def test_money_subtraction():
    first = Money("200.00")
    second = Money("75.25")
    diff = first - second
    assert diff.amount == Decimal("124.75")


class TestMoneyComparisons:

    def test_greater_than(self):
        bigger = Money("100.00")
        smaller = Money("50.00")
        assert bigger > smaller
        assert not (smaller > bigger)

    def test_less_than_operator(self):
        a = Money(Decimal("10.00"))
        b = Money(Decimal("20.00"))

        assert a < b
        assert not b < a

    def test_equality_check(self):
        money1 = Money("100.00")
        money2 = Money(Decimal("100.00"))
        money3 = Money("200.00")

        assert money1 == money2
        assert money1 != money3

    def test_greater_or_equal(self):
        m1 = Money("100.00")
        m2 = Money("100.00")
        m3 = Money("50.00")

        assert m1 >= m2
        assert m1 >= m3
        assert not (m3 >= m1)


class TestMoneyRounding:
    def test_half_even_rounding_up(self):
        m = Money(Decimal("10.125"))
        assert str(m) == "10.12"

    def test_half_even_rounding_exact(self):
        precise = Money(Decimal("99.99"))
        assert precise.amount == Decimal("99.99")

    def test_rounding_precision(self):
        money = Money(Decimal("10.555"))
        assert money.amount == Decimal("10.56")

        money2 = Money(Decimal("10.545"))
        assert money2.amount == Decimal("10.54")

    def test_multiple_decimals_get_rounded(self):
        m = Money(Decimal("123.4567890"))
        assert m.amount == Decimal("123.46")


def test_multiplication_by_factor():
    base = Money("100.00")
    result = base * 1.16

    assert result.amount == Decimal("116.00")


def test_reverse_multiplication():
    m = Money("50.00")
    r1 = m * 2
    r2 = 2 * m

    assert r1 == r2
    assert r1.amount == Decimal("100.00")


class TestMoneyDivision:
    def test_divide_by_number(self):
        total = Money("100.00")
        half = total / 2
        assert half.amount == Decimal("50.00")

    def test_division_with_rounding(self):
        m = Money("100.00")
        result = m / 3
        assert result.amount == Decimal("33.33")


def test_money_negation():
    positive = Money("100.00")
    negative = -positive

    assert negative.amount == Decimal("-100.00")
    assert negative.is_negative()


def test_is_zero():
    zero = Money.zero()
    assert zero.is_zero()

    not_zero = Money("0.01")
    assert not not_zero.is_zero()


def test_is_negative_method():
    neg = Money("-50.00")
    pos = Money("50.00")

    assert neg.is_negative()
    assert not pos.is_negative()


def test_string_representation():
    m = Money("1234.56")
    assert str(m) == "1234.56"


def test_repr_format():
    m = Money("100.00")
    assert repr(m) == "Money(100.00)"


def test_money_is_hashable():
    m1 = Money("100.00")
    m2 = Money("100.00")
    m3 = Money("200.00")

    money_set = {m1, m2, m3}
    assert len(money_set) == 2


def test_immutability():
    m = Money("100.00")

    with pytest.raises(Exception):
        m.amount = Decimal("200.00")


def test_complex_calculation():
    labor = Money("10000.00")
    component1 = Money("1500.00")
    component2 = Money("840.00")

    subtotal = labor + component1 + component2
    assert subtotal.amount == Decimal("12340.00")

    authorized = subtotal * Decimal("1.16")
    assert authorized.amount == Decimal("14314.40")

    limit = authorized * Decimal("1.10")
    assert limit.amount == Decimal("15745.84")
