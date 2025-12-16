from decimal import Decimal
from typing import List

from src.domain.value_objects.money import Money
from src.domain.entities.service import Service


class AuthorizationCalculator:
    multiplier = Decimal("1.16")

    def calculate_from_services(self, services: List[Service]) -> tuple[Money, Money]:
        if not services:
            return Money.zero(), Money.zero()

        subtotal = self._sum_estimated_costs(services)
        authorized = Money(subtotal.amount * self.multiplier)
        return subtotal, authorized

    def calculate_real_costs(self, services: List[Service]) -> Money:
        total = Decimal("0.00")

        for svc in services:
            labor = svc.labor_real_cost.amount if svc.labor_real_cost else svc.labor_estimated_cost.amount
            total += labor

            for comp in svc.components:
                if comp.real_cost:
                    total += comp.real_cost.amount

        return Money(total)

    def _sum_estimated_costs(self, services: List[Service]) -> Money:
        total = Decimal("0.00")

        for svc in services:
            total += svc.labor_estimated_cost.amount
            for comp in svc.components:
                total += comp.estimated_cost.amount

        return Money(total)


authorization_calculator = AuthorizationCalculator()
