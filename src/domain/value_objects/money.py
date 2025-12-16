from __future__ import annotations
from decimal import Decimal, ROUND_HALF_EVEN
from dataclasses import dataclass
from typing import Union


@dataclass(frozen=True)
class Money:
    amount: Decimal

    def __post_init__(self):
        if not isinstance(self.amount, Decimal):
            normalized = Decimal(str(self.amount))
        else:
            normalized = self.amount

        rounded = normalized.quantize(
            Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        object.__setattr__(self, "amount", rounded)

    def __add__(self, other: Money) -> Money:
        return Money(self.amount + other.amount)

    def __sub__(self, other: Money) -> Money:
        return Money(self.amount - other.amount)

    def __mul__(self, factor: Union[Decimal, int, float]) -> Money:
        return Money(self.amount * Decimal(str(factor)))

    def __rmul__(self, factor: Union[Decimal, int, float]) -> Money:
        return self.__mul__(factor)

    def __truediv__(self, divisor: Union[Decimal, int, float]) -> Money:
        return Money(self.amount / Decimal(str(divisor)))

    def __neg__(self) -> Money:
        return Money(-self.amount)

    def __lt__(self, other: Money) -> bool:
        return self.amount < other.amount

    def __le__(self, other: Money) -> bool:
        return self.amount <= other.amount

    def __gt__(self, other: Money) -> bool:
        return self.amount > other.amount

    def __ge__(self, other: Money) -> bool:
        return self.amount >= other.amount

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return False
        return self.amount == other.amount

    def __hash__(self) -> int:
        return hash(self.amount)

    def __str__(self) -> str:
        return f"{self.amount:.2f}"

    def __repr__(self) -> str:
        return f"Money({self.amount})"

    def is_zero(self) -> bool:
        return self.amount == Decimal("0.00")

    def is_negative(self) -> bool:
        return self.amount < Decimal("0.00")

    @classmethod
    def zero(cls) -> Money:
        return cls(Decimal("0.00"))
