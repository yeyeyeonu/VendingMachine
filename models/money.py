from __future__ import annotations

from dataclasses import asdict, dataclass, field


COIN_UNITS = (500, 100, 50, 10)
VALID_UNITS = (1000, 500, 100, 50, 10)


@dataclass
class Money:
    current_amount: int = 0
    inserted_bill_total: int = 0
    coins: dict[int, int] = field(default_factory=lambda: {10: 10, 50: 10, 100: 10, 500: 10})

    def to_dict(self) -> dict:
        data = asdict(self)
        data["coins"] = {str(k): v for k, v in self.coins.items()}
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Money":
        coins = {int(k): int(v) for k, v in data.get("coins", {}).items()}
        for unit in COIN_UNITS:
            coins.setdefault(unit, 10)
        return cls(
            current_amount=int(data.get("current_amount", 0)),
            inserted_bill_total=int(data.get("inserted_bill_total", 0)),
            coins=coins,
        )

    def reset_session(self) -> None:
        self.current_amount = 0
        self.inserted_bill_total = 0
