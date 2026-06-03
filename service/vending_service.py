from __future__ import annotations

import threading
import uuid
from datetime import datetime

from models.drink import DrinkLinkedList, PriceTree
from models.sale import Sale
from network.client_socket import ClientSocket
from service.money_service import MoneyService
from storage.file_manager import append_sale, load_drinks, load_money, save_drinks


class VendingService:
    def __init__(self, machine_id: str = "Client1", server_host: str = "127.0.0.1", server_port: int = 9001):
        self.machine_id = machine_id
        self.server_host = server_host
        self.server_port = server_port
        self.lock = threading.Lock()
        self.admin_mode = False
        self.reload()

    def reload(self) -> None:
        self.drinks = load_drinks()
        self.drink_list = DrinkLinkedList(self.drinks)
        self.price_tree = PriceTree(self.drinks)
        self.money = load_money()
        self.money_service = MoneyService(self.money)

    def set_admin_mode(self, enabled: bool) -> None:
        with self.lock:
            self.admin_mode = enabled

    def check_inserted_money(self) -> int:
        return self.money.current_amount

    def insert_money(self, unit: int) -> int:
        with self.lock:
            return self.money_service.insert_money(unit)

    def get_available_drinks(self):
        return self.price_tree.affordable(self.money.current_amount)

    def purchase_drink(self, drink_code: int) -> Sale:
        with self.lock:
            if self.admin_mode:
                raise RuntimeError("관리자 모드 실행 중에는 구매할 수 없습니다.")
            drink = self.drink_list.find(drink_code)
            if drink.sold_out or drink.stock <= 0:
                raise RuntimeError("품절된 음료입니다.")
            if not self.money_service.can_purchase(drink.price):
                raise RuntimeError("투입 금액이 부족합니다.")
            change_amount = self.money.current_amount - drink.price
            if not self.money_service.can_return_change(change_amount):
                raise RuntimeError("거스름돈 없음")

            user_paid = self.money.current_amount
            change_map = self.money_service.commit_purchase(drink.price)
            change = sum(unit * count for unit, count in change_map.items())
            drink.decrease_stock()
            save_drinks(self.drinks)

            sale = Sale(
                sale_id=str(uuid.uuid4()),
                drink_code=drink.drink_code,
                drink_name=drink.name,
                price=drink.price,
                quantity=1,
                user_paid=user_paid,
                change=change,
                date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            )
            append_sale(sale.to_dict())
            self.create_server_data("SALE", sale.to_dict())
            return sale

    def return_money(self) -> dict[int, int]:
        with self.lock:
            return self.money_service.return_change()

    def create_server_data(self, message_type: str, payload: dict) -> None:
        client = ClientSocket(self.server_host, self.server_port)
        client.send_async(message_type, self.machine_id, payload)
