from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any
from uuid import uuid4


@dataclass(frozen=True)
class DomainEvent:

    event_type: str
    timestamp: datetime
    event_id: str = ""
    meta_data: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if not self.event_id:
            object.__setattr__(self, 'event_id', str(uuid4()))
