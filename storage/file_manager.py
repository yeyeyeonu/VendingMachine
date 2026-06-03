from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from models.drink import Drink
from models.money import Money
from storage.paths import ADMIN_FILE, DATA_DIR, DRINKS_FILE, MONEY_FILE, SALES_FILE


DEFAULT_DRINKS = [
    Drink(1, "믹스커피", 200),
    Drink(2, "고급믹스커피", 300),
    Drink(3, "물", 450),
    Drink(4, "캔커피", 500),
    Drink(5, "이온음료", 550),
    Drink(6, "고급캔커피", 700),
    Drink(7, "탄산음료", 750),
    Drink(8, "특화음료", 800),
]


def _read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return default


def _write_json(path: Path, data: Any) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def initialize_data() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not DRINKS_FILE.exists():
        save_drinks(DEFAULT_DRINKS)
    if not MONEY_FILE.exists():
        save_money(Money())
    if not SALES_FILE.exists():
        save_sales([])
    if not ADMIN_FILE.exists():
        save_admin({"password": "Admin123!"})


def load_drinks() -> list[Drink]:
    initialize_data()
    return [Drink.from_dict(item) for item in _read_json(DRINKS_FILE, [])]


def save_drinks(drinks: list[Drink]) -> None:
    _write_json(DRINKS_FILE, [drink.to_dict() for drink in drinks])


def load_money() -> Money:
    initialize_data()
    return Money.from_dict(_read_json(MONEY_FILE, Money().to_dict()))


def save_money(money: Money) -> None:
    _write_json(MONEY_FILE, money.to_dict())


def load_sales() -> list[dict]:
    initialize_data()
    return _read_json(SALES_FILE, [])


def save_sales(sales: list[dict]) -> None:
    _write_json(SALES_FILE, sales)


def append_sale(sale: dict) -> None:
    sales = load_sales()
    sales.append(sale)
    save_sales(sales)


def load_admin() -> dict:
    initialize_data()
    return _read_json(ADMIN_FILE, {"password": "Admin123!"})


def save_admin(data: dict) -> None:
    _write_json(ADMIN_FILE, data)
