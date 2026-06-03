from __future__ import annotations

from copy import deepcopy

from models.money import COIN_UNITS, VALID_UNITS, Money
from storage.file_manager import save_money


class MoneyService:
    MAX_TOTAL_AMOUNT = 7000
    MAX_BILL_AMOUNT = 5000

    def __init__(self, money: Money):
        self.money = money

    def insert_money(self, unit: int) -> int:
        if unit not in VALID_UNITS:
            raise ValueError("입력 가능한 화폐는 10원, 50원, 100원, 500원, 1,000원입니다.")
        if self.money.current_amount + unit > self.MAX_TOTAL_AMOUNT:
            raise ValueError("총 투입 금액은 7,000원을 초과할 수 없습니다.")
        if unit == 1000 and self.money.inserted_bill_total + unit > self.MAX_BILL_AMOUNT:
            raise ValueError("지폐 투입 금액은 5,000원을 초과할 수 없습니다.")

        self.money.current_amount += unit
        if unit == 1000:
            self.money.inserted_bill_total += unit
        else:
            self.money.coins[unit] = self.money.coins.get(unit, 0) + 1
        save_money(self.money)
        return self.money.current_amount

    def can_purchase(self, price: int) -> bool:
        return self.money.current_amount >= price

    def calculate_change(self, amount: int) -> dict[int, int]:
        remain = amount
        snapshot = deepcopy(self.money.coins)
        result = {unit: 0 for unit in COIN_UNITS}
        for unit in COIN_UNITS:
            count = min(remain // unit, snapshot.get(unit, 0))
            result[unit] = count
            remain -= unit * count
        if remain != 0:
            raise ValueError("거스름돈 없음")
        return result

    def can_return_change(self, amount: int) -> bool:
        try:
            self.calculate_change(amount)
            return True
        except ValueError:
            return False

    def return_change(self, amount: int | None = None) -> dict[int, int]:
        if amount is None:
            amount = self.money.current_amount
        change_map = self.calculate_change(amount)
        for unit, count in change_map.items():
            self.money.coins[unit] -= count
        self.money.reset_session()
        save_money(self.money)
        return change_map

    def commit_purchase(self, price: int) -> dict[int, int]:
        change = self.money.current_amount - price
        change_map = self.calculate_change(change)
        for unit, count in change_map.items():
            self.money.coins[unit] -= count
        self.money.reset_session()
        save_money(self.money)
        return change_map
