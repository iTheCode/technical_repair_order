from datetime import datetime
from decimal import Decimal
from typing import List, TYPE_CHECKING

from sqlalchemy import (
    Column,
    String,
    DateTime,
    Numeric,
    Enum as SQLEnum,
    Index
)
from sqlalchemy.orm import relationship, Mapped

from sqlalchemy.sql import func
from src.infrastructure.persistence.database import Base
from src.domain.enums.order_status import OrderStatus

if TYPE_CHECKING:
    from src.infrastructure.persistence.models.service_model import ServiceModel
    from src.infrastructure.persistence.models.authorization_model import AuthorizationModel
    from src.infrastructure.persistence.models.event_model import EventModel


class RepairOrderModel(Base):
    __tablename__ = "repair_orders"
    order_id = Column(String(50), primary_key=True, nullable=False)
    customer = Column(String(200), nullable=False, index=True)
    vehicle = Column(String(50), nullable=False, index=True)
    status = Column(String(30), nullable=False,
                    default=OrderStatus.CREATED.value, index=True)
    subtotal_estimated = Column(Numeric(precision=12, scale=2), nullable=True)
    real_total = Column(Numeric(precision=12, scale=2), nullable=True)
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=False,
                        default=func.now(), onupdate=func.now())

    services: Mapped[List["ServiceModel"]] = relationship(
        "ServiceModel", back_populates="order", cascade="all, delete-orphan", order_by="ServiceModel.service_index", lazy="joined")
    authorizations: Mapped[List["AuthorizationModel"]] = relationship(
        "AuthorizationModel", back_populates="order", cascade="all, delete-orphan", order_by="AuthorizationModel.version", lazy="joined")
    events: Mapped[List["DomainEventModel"]] = relationship(
        "DomainEventModel", back_populates="order", cascade="all, delete-orphan", order_by="DomainEventModel.timestamp", lazy="select")
