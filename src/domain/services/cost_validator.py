from decimal import Decimal
from dataclasses import dataclass
from typing import Optional

from src.domain.value_objects.money import Money


@dataclass(frozen=True)
class CostValidationResult:

    authorized_amount: Money
    limit: Money
    real_total: Money
    excess_amount: Optional[Money] = None

    @property
    def requires_reauthorization(self) -> bool:
        return self.excess_amount is not None


class CostValidator:
    LIMIT_FACTOR = Decimal("1.10")

    def validate(self, real_total: Money, authorized_amount: Money) -> CostValidationResult:
        limit = Money(authorized_amount.amount * self.LIMIT_FACTOR)

        excess = None
        if real_total > limit:
            excess = real_total - limit

        return CostValidationResult(
            authorized_amount=authorized_amount,
            limit=limit,
            real_total=real_total,
            excess_amount=excess
        )


cost_validator = CostValidator()
