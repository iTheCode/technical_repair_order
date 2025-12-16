from dataclasses import dataclass
from typing import Optional
from src.domain.value_objects.money import Money


@dataclass
class Component:
    description: str
    estimated_cost: Money
    real_cost: Optional[Money] = None

    @classmethod
    def create(cls, description: str, estimated_cost: Money):
        if not description or not description.strip():
            raise ValueError("Descripción requerida")
        return cls(description=description.strip(), estimated_cost=estimated_cost)

    @property
    def effective_cost(self) -> Money:
        return self.real_cost if self.real_cost else self.estimated_cost

    @property
    def has_real_cost(self) -> bool:
        return self.real_cost is not None

    def set_real_cost(self, cost: Money) -> None:
        if cost.is_negative():
            raise ValueError("Costo no puede ser negativo")
        self.real_cost = cost

    @classmethod
    def reconstitute(cls, **kwargs):
        return cls(**kwargs)
