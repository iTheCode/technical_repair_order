from datetime import datetime
from typing import Dict, Any, TYPE_CHECKING

from sqlalchemy import (
    Column,
    String,
    Integer,
    DateTime,
    JSON,
    ForeignKey,
    Index,
    Text
)
from sqlalchemy.orm import relationship, Mapped
from sqlalchemy.sql import func

from src.infrastructure.persistence.database import Base

if TYPE_CHECKING:
    from src.infrastructure.persistence.models.repair_order_model import RepairOrderModel


class DomainEventModel(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(String(36), unique=True, nullable=False, index=True)
    order_id = Column(String(50), ForeignKey(
        "repair_orders.order_id", ondelete="CASCADE"), nullable=False, index=True)
    event_type = Column(String(50), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    meta_data = Column(JSON, nullable=True, default=dict)
    sequence_number = Column(Integer, nullable=True)
    created_at = Column(DateTime, nullable=False, default=func.now())

    order: Mapped["RepairOrderModel"] = relationship(
        "RepairOrderModel", back_populates="events")
