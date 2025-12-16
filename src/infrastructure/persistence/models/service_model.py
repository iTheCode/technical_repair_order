from datetime import datetime
from decimal import Decimal
from typing import List, TYPE_CHECKING

from sqlalchemy import (
    Column,
    String,
    Integer,
    Boolean,
    DateTime,
    Numeric,
    ForeignKey,
    Index,
    CheckConstraint
)
from sqlalchemy.orm import relationship, Mapped

from sqlalchemy.sql import func
from src.infrastructure.persistence.database import Base

if TYPE_CHECKING:
    from src.infrastructure.persistence.models.repair_order_model import RepairOrderModel
    from src.infrastructure.persistence.models.component_model import ComponentModel


class ServiceModel(Base):
    __tablename__ = "services"
    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(String(50), ForeignKey(
        "repair_orders.order_id", ondelete="CASCADE"), nullable=False, index=True)
    service_index = Column(Integer, nullable=False)
    description = Column(String(500), nullable=False)
    labor_estimated_cost = Column(
        Numeric(precision=12, scale=2), nullable=False)
    labor_real_cost = Column(Numeric(precision=12, scale=2), nullable=True)
    is_completed = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=False,
                        default=func.now(), onupdate=func.now())
    order: Mapped["RepairOrderModel"] = relationship(
        "RepairOrderModel", back_populates="services")
    components: Mapped[List["ComponentModel"]] = relationship(
        "ComponentModel", back_populates="service", cascade="all, delete-orphan", order_by="ComponentModel.component_index", lazy="joined")
