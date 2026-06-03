from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any


@dataclass
class ProtocolMessage:
    message_type: str
    machine_id: str
    payload: dict[str, Any]
    timestamp: str

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False) + "\n"

    @classmethod
    def create(cls, message_type: str, machine_id: str, payload: dict[str, Any]) -> "ProtocolMessage":
        return cls(message_type, machine_id, payload, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    @classmethod
    def from_json(cls, data: str) -> "ProtocolMessage":
        item = json.loads(data)
        return cls(
            message_type=item["message_type"],
            machine_id=item["machine_id"],
            payload=item.get("payload", {}),
            timestamp=item.get("timestamp", ""),
        )
