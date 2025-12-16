from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, Optional
from uuid import uuid4


@dataclass
class DomainEvent:
    _event_id: str
    _order_id: str
    _event_type: str
    _timestamp: datetime
    _meta_data: Dict[str, Any] = field(default_factory=dict)
    _sequence_number: Optional[int] = field(default=None)
    _created_at: Optional[datetime] = field(default=None)

    @classmethod
    def create(
        cls,
        order_id: str,
        event_type: str,
        timestamp: datetime,
        meta_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None
    ) -> DomainEvent:
        if not order_id:
            raise ValueError("El order_id es requerido")

        if not event_type:
            raise ValueError("El tipo de evento es requerido")

        now = datetime.utcnow()

        return cls(
            _event_id=str(uuid4()),
            _order_id=order_id,
            _event_type=event_type.upper(),
            _timestamp=timestamp,
            _meta_data=meta_data or {},
            _sequence_number=sequence_number,
            _created_at=now
        )

    @classmethod
    def reconstitute(
        cls,
        event_id: str,
        order_id: str,
        event_type: str,
        timestamp: datetime,
        meta_data: Dict[str, Any],
        sequence_number: Optional[int] = None,
        created_at: Optional[datetime] = None
    ) -> DomainEvent:
        return cls(
            _event_id=event_id,
            _order_id=order_id,
            _event_type=event_type,
            _timestamp=timestamp,
            _meta_data=meta_data,
            _sequence_number=sequence_number,
            _created_at=created_at
        )

    @classmethod
    def from_value_object(
        cls,
        order_id: str,
        event: "DomainEvent",
        sequence_number: Optional[int] = None
    ) -> DomainEvent:
        return cls(
            _event_id=event.event_id,
            _order_id=order_id,
            _event_type=event.event_type,
            _timestamp=event.timestamp,
            _meta_data=event.meta_data,
            _sequence_number=sequence_number,
            _created_at=datetime.utcnow()
        )

    @property
    def event_id(self) -> str:
        return self._event_id

    @property
    def order_id(self) -> str:
        return self._order_id

    @property
    def event_type(self) -> str:
        return self._event_type

    @property
    def timestamp(self) -> datetime:
        return self._timestamp

    @property
    def meta_data(self) -> Dict[str, Any]:
        return dict(self._meta_data)

    @property
    def sequence_number(self) -> Optional[int]:
        return self._sequence_number

    @property
    def created_at(self) -> Optional[datetime]:
        return self._created_at

    def get_meta_data(self, key: str, default: Any = None) -> Any:
        return self._meta_data.get(key, default)

    def to_value_object(self) -> "DomainEvent":
        from src.domain.value_objects.event import DomainEvent

        return DomainEvent.reconstitute(
            event_id=self._event_id,
            event_type=self._event_type,
            timestamp=self._timestamp,
            meta_data=self._meta_data
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_id": self._event_id,
            "order_id": self._order_id,
            "type": self._event_type,
            "ts": self._timestamp.isoformat(),
            "meta_data": self._meta_data,
            "sequence_number": self._sequence_number,
            "created_at": self._created_at.isoformat() if self._created_at else None
        }
