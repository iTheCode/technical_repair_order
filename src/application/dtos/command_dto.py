from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, Optional
from decimal import Decimal


@dataclass(frozen=True)
class ComponentDataDTO:
    description: str
    estimated_cost: Decimal


@dataclass(frozen=True)
class ServiceDataDTO:
    description: str
    labor_estimated_cost: Decimal
    components: list[ComponentDataDTO] = field(default_factory=list)


@dataclass(frozen=True)
class CommandDTO:
    op: str
    timestamp: datetime
    data: Dict[str, Any]

    def get_order_id(self) -> Optional[str]:
        return self.data.get("order_id")

    def get_service_data(self) -> Optional[ServiceDataDTO]:
        service_raw = self.data.get("service")
        if not service_raw:
            return None

        components = [
            ComponentDataDTO(
                description=c["description"],
                estimated_cost=Decimal(c["estimated_cost"])
            )
            for c in service_raw.get("components", [])
        ]

        return ServiceDataDTO(
            description=service_raw["description"],
            labor_estimated_cost=Decimal(service_raw["labor_estimated_cost"]),
            components=components
        )

    def get_decimal(self, key: str) -> Optional[Decimal]:
        """Extrae valor decimal del comando"""
        value = self.data.get(key)
        return Decimal(str(value)) if value is not None else None

    def get_int(self, key: str) -> Optional[int]:
        val = self.data.get(key)
        if val is None:
            return None
        return int(val)

    def get_bool(self, key: str, default: bool = False) -> bool:
        return self.data.get(key, default)

    def get_string(self, key: str) -> Optional[str]:
        return self.data.get(key)
