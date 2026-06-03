from __future__ import annotations

import re
import threading

from models.drink import DrinkLinkedList
from service.sales_service import SalesService
from storage.file_manager import load_admin, load_drinks, load_money, save_admin, save_drinks, save_money


class AdminService:
    MIN_KEEP_COINS = 2

    def __init__(self):
        self.lock = threading.Lock()
        self.admin_mode = False

    def validate_password(self, password: str) -> bool:
        return len(password) >= 8 and bool(re.search(r"\d", password)) and bool(re.search(r"[^A-Za-z0-9]", password))

    def login(self, password: str) -> bool:
        admin = load_admin()
        ok = admin.get("password") == password
        self.admin_mode = ok
        return ok

    def logout(self) -> None:
        self.admin_mode = False

    def change_password(self, new_password: str) -> None:
        if not self.validate_password(new_password):
            raise ValueError("비밀번호는 숫자와 특수문자를 포함한 8자리 이상이어야 합니다.")
        save_admin({"password": new_password})

    def view_stock(self):
        return load_drinks()

    def add_stock(self, drink_code: int, quantity: int) -> None:
        with self.lock:
            drinks = load_drinks()
            drink = DrinkLinkedList(drinks).find(drink_code)
            drink.add_stock(quantity)
            save_drinks(drinks)

    def view_money(self):
        return load_money()

    def collect_money(self) -> int:
        with self.lock:
            money = load_money()
            collected = 0
            for unit, count in list(money.coins.items()):
                removable = max(0, count - self.MIN_KEEP_COINS)
                money.coins[unit] -= removable
                collected += removable * unit
            save_money(money)
            return collected

    def update_price(self, drink_code: int, price: int) -> None:
        if price <= 0:
            raise ValueError("가격은 1원 이상이어야 합니다.")
        with self.lock:
            drinks = load_drinks()
            drink = DrinkLinkedList(drinks).find(drink_code)
            drink.price = price
            save_drinks(drinks)

    def update_name(self, drink_code: int, name: str) -> None:
        if not name.strip():
            raise ValueError("음료 이름을 입력해야 합니다.")
        with self.lock:
            drinks = load_drinks()
            drink = DrinkLinkedList(drinks).find(drink_code)
            drink.name = name.strip()
            save_drinks(drinks)

    def view_sales(self) -> dict:
        sales = SalesService()
        return {
            "daily": sales.daily_sales(),
            "monthly": sales.monthly_sales(),
            "drink": sales.drink_sales(),
        }
