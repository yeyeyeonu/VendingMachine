from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass
class Sale:
    sale_id: str
    drink_code: int
    drink_name: str
    price: int
    quantity: int
    user_paid: int
    change: int
    date: str

    @property
    def total_price(self) -> int:
        return self.price * self.quantity

    def to_dict(self) -> dict:
        data = asdict(self)
        data["total_price"] = self.total_price
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Sale":
        return cls(
            sale_id=str(data["sale_id"]),
            drink_code=int(data["drink_code"]),
            drink_name=str(data["drink_name"]),
            price=int(data["price"]),
            quantity=int(data.get("quantity", 1)),
            user_paid=int(data.get("user_paid", 0)),
            change=int(data.get("change", 0)),
            date=str(data["date"]),
        )
