from decimal import Decimal
from typing import TYPE_CHECKING
from sqlalchemy import (
    Column,
    String,
    Integer,
    DateTime,
    Numeric,
    ForeignKey,
    Index,
    CheckConstraint
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship, Mapped

from src.infrastructure.persistence.database import Base

if TYPE_CHECKING:
    from src.infrastructure.persistence.models.repair_order_model import RepairOrderModel


class AuthorizationModel(Base):
    __tablename__ = "authorizations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(String(50), ForeignKey(
        "repair_orders.order_id", ondelete="CASCADE"), nullable=False, index=True)
    version = Column(Integer, nullable=False)
    authorized_amount = Column(Numeric(precision=12, scale=2), nullable=False)
    authorized_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, nullable=False, default=func.now())
    order: Mapped["RepairOrderModel"] = relationship(
        "RepairOrderModel",
        back_populates="authorizations"
    )
