from dataclasses import dataclass, field
from typing import List, Optional

from src.domain.entities.component import Component
from src.domain.value_objects.money import Money


@dataclass
class Service:
    description: str
    labor_estimated_cost: Money
    components: List[Component] = field(default_factory=list)
    labor_real_cost: Optional[Money] = None
    is_completed: bool = False

    @classmethod
    def create(cls, description: str, labor_estimated_cost: Money,
               components: Optional[List[Component]] = None):
        if not description or labor_estimated_cost.is_negative():
            raise ValueError("Descripción vacía o costo negativo")

        return cls(
            description=description.strip(),
            labor_estimated_cost=labor_estimated_cost,
            components=list(components) if components else []
        )

    @property
    def total_estimated_cost(self) -> Money:
        total = self.labor_estimated_cost
        for comp in self.components:
            total = total + comp.estimated_cost
        return total

    @property
    def total_effective_cost(self) -> Money:
        labor = self.labor_real_cost if self.labor_real_cost else self.labor_estimated_cost
        total = labor

        for comp in self.components:
            total = total + comp.effective_cost

        return total

    def add_component(self, component: Component) -> None:
        if not component:
            raise ValueError("Componente inválido")
        self.components.append(component)

    def get_component(self, index: int) -> Component:
        if index < 1 or index > len(self.components):
            raise IndexError(
                f"Índice {index} fuera de rango (1-{len(self.components)})")
        return self.components[index - 1]

    def set_labor_real_cost(self, cost: Money) -> None:
        if cost.is_negative():
            raise ValueError("Costo no puede ser negativo")
        self.labor_real_cost = cost

    def set_component_real_cost(self, index: int, cost: Money) -> None:
        comp = self.get_component(index)
        comp.set_real_cost(cost)

    def mark_as_completed(self) -> None:
        self.is_completed = True

    @classmethod
    def reconstitute(cls, **kwargs):
        return cls(**kwargs)
