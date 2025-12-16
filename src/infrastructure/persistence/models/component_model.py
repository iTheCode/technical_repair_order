from datetime import datetime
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
    from src.infrastructure.persistence.models.service_model import ServiceModel


class ComponentModel(Base):
    __tablename__ = "components"
    id = Column(Integer, primary_key=True, autoincrement=True)
    service_id = Column(Integer, ForeignKey(
        "services.id", ondelete="CASCADE"), nullable=False, index=True)
    component_index = Column(Integer, nullable=False)
    description = Column(String(300), nullable=False)
    estimated_cost = Column(Numeric(precision=12, scale=2), nullable=False)
    real_cost = Column(Numeric(precision=12, scale=2), nullable=True)
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=False,
                        default=func.now(), onupdate=func.now())
    service: Mapped["ServiceModel"] = relationship(
        "ServiceModel", back_populates="components")
