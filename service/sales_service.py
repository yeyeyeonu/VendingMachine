from __future__ import annotations

from collections import defaultdict
from datetime import datetime

from models.sale import Sale
from storage.file_manager import load_sales


class SalesService:
    def __init__(self):
        self.sales = [Sale.from_dict(item) for item in load_sales()]

    def refresh(self) -> None:
        self.sales = [Sale.from_dict(item) for item in load_sales()]

    def daily_sales(self, date: str | None = None) -> int:
        self.refresh()
        target = date or datetime.now().strftime("%Y-%m-%d")
        return sum(sale.total_price for sale in self.sales if sale.date.startswith(target))

    def monthly_sales(self, month: str | None = None) -> int:
        self.refresh()
        target = month or datetime.now().strftime("%Y-%m")
        return sum(sale.total_price for sale in self.sales if sale.date.startswith(target))

    def drink_sales(self) -> dict[str, int]:
        self.refresh()
        result: dict[str, int] = defaultdict(int)
        for sale in self.sales:
            result[sale.drink_name] += sale.total_price
        return dict(result)

    def sort_sales(self, key: str = "date", reverse: bool = False) -> list[Sale]:
        self.refresh()
        if key == "amount":
            return sorted(self.sales, key=lambda sale: sale.total_price, reverse=reverse)
        if key == "drink":
            return sorted(self.sales, key=lambda sale: sale.drink_name, reverse=reverse)
        return sorted(self.sales, key=lambda sale: sale.date, reverse=reverse)

    def search_sales_by_date(self, date: str) -> list[Sale]:
        self.refresh()
        return [sale for sale in self.sales if sale.date.startswith(date)]
