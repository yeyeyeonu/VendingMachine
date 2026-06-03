from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Iterable, Optional


@dataclass
class Drink:
    drink_code: int
    name: str
    price: int
    stock: int = 10
    sold_out: bool = False
    sold_out_date: str | None = None

    def can_buy(self, amount: int) -> bool:
        return amount >= self.price and self.stock > 0 and not self.sold_out

    def decrease_stock(self) -> None:
        if self.stock <= 0:
            self.sold_out = True
            raise ValueError("품절된 음료입니다.")
        self.stock -= 1
        if self.stock == 0:
            self.sold_out = True

    def add_stock(self, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("보충 수량은 1개 이상이어야 합니다.")
        self.stock += quantity
        self.sold_out = False
        self.sold_out_date = None

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Drink":
        return cls(
            drink_code=int(data["drink_code"]),
            name=str(data["name"]),
            price=int(data["price"]),
            stock=int(data.get("stock", 10)),
            sold_out=bool(data.get("sold_out", False)),
            sold_out_date=data.get("sold_out_date"),
        )


class DrinkNode:
    def __init__(self, drink: Drink):
        self.drink = drink
        self.next: Optional["DrinkNode"] = None


class DrinkLinkedList:
    """Linked List used to manage the drink list required by the project."""

    def __init__(self, drinks: Iterable[Drink] = ()):
        self.head: Optional[DrinkNode] = None
        for drink in drinks:
            self.append(drink)

    def append(self, drink: Drink) -> None:
        node = DrinkNode(drink)
        if self.head is None:
            self.head = node
            return
        current = self.head
        while current.next is not None:
            current = current.next
        current.next = node

    def find(self, drink_code: int) -> Drink:
        current = self.head
        while current is not None:
            if current.drink.drink_code == drink_code:
                return current.drink
            current = current.next
        raise KeyError(f"음료 코드 {drink_code}를 찾을 수 없습니다.")

    def to_list(self) -> list[Drink]:
        result: list[Drink] = []
        current = self.head
        while current is not None:
            result.append(current.drink)
            current = current.next
        return result


class PriceTreeNode:
    def __init__(self, drink: Drink):
        self.drinks = [drink]
        self.price = drink.price
        self.left: Optional["PriceTreeNode"] = None
        self.right: Optional["PriceTreeNode"] = None


class PriceTree:
    """Binary search tree for finding drinks affordable with inserted money."""

    def __init__(self, drinks: Iterable[Drink] = ()):
        self.root: Optional[PriceTreeNode] = None
        for drink in drinks:
            self.insert(drink)

    def insert(self, drink: Drink) -> None:
        if self.root is None:
            self.root = PriceTreeNode(drink)
            return
        current = self.root
        while True:
            if drink.price == current.price:
                current.drinks.append(drink)
                return
            if drink.price < current.price:
                if current.left is None:
                    current.left = PriceTreeNode(drink)
                    return
                current = current.left
            else:
                if current.right is None:
                    current.right = PriceTreeNode(drink)
                    return
                current = current.right

    def affordable(self, amount: int) -> list[Drink]:
        result: list[Drink] = []

        def walk(node: Optional[PriceTreeNode]) -> None:
            if node is None:
                return
            walk(node.left)
            if node.price <= amount:
                result.extend(d for d in node.drinks if d.stock > 0 and not d.sold_out)
                walk(node.right)

        walk(self.root)
        return result
