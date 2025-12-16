from dataclasses import dataclass
from datetime import datetime

from src.domain.value_objects.money import Money


@dataclass(frozen=True)
class Authorization:
    version: int
    authorized_amount: Money
    authorized_at: datetime

    @classmethod
    def create_initial(cls, authorized_amount: Money, timestamp: datetime) -> "Authorization":
        if authorized_amount.is_negative():
            raise ValueError("Monto no puede ser negativo")
        return cls(version=1, authorized_amount=authorized_amount, authorized_at=timestamp)

    @classmethod
    def create_reauthorization(cls, previous_version: int, new_amount: Money,
                               timestamp: datetime) -> "Authorization":
        if new_amount.is_negative():
            raise ValueError("Monto no puede ser negativo")
        return cls(version=previous_version + 1, authorized_amount=new_amount, authorized_at=timestamp)
