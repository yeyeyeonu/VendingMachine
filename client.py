from __future__ import annotations

import tkinter as tk
from tkinter import messagebox

from service.vending_service import VendingService
from storage.file_manager import initialize_data


class VendingClientApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("자판기")
        self.service = VendingService()

        self.amount_var = tk.StringVar()
        self.status_var = tk.StringVar(value="화폐를 투입하세요.")

        top = tk.Frame(root, padx=12, pady=8)
        top.pack(fill="x")
        tk.Label(top, text="현재 투입 금액").pack(side="left")
        tk.Label(top, textvariable=self.amount_var, width=12).pack(side="left")
        tk.Label(top, textvariable=self.status_var, fg="blue").pack(side="left", padx=12)

        money_frame = tk.LabelFrame(root, text="화폐 투입", padx=12, pady=8)
        money_frame.pack(fill="x", padx=12, pady=6)
        for unit in (10, 50, 100, 500, 1000):
            tk.Button(money_frame, text=f"{unit}원", command=lambda u=unit: self.insert_money(u), width=8).pack(side="left", padx=3)
        tk.Button(money_frame, text="반환", command=self.return_money, width=8).pack(side="left", padx=10)

        self.drink_frame = tk.LabelFrame(root, text="음료 선택", padx=12, pady=8)
        self.drink_frame.pack(fill="both", expand=True, padx=12, pady=6)
        self.drink_buttons: dict[int, tk.Button] = {}

        self.refresh()

    def refresh(self) -> None:
        self.service.reload()
        self.amount_var.set(f"{self.service.check_inserted_money()}원")
        for widget in self.drink_frame.winfo_children():
            widget.destroy()
        available_codes = {drink.drink_code for drink in self.service.get_available_drinks()}
        for idx, drink in enumerate(self.service.drinks):
            state = "normal" if drink.drink_code in available_codes else "disabled"
            text = f"{drink.drink_code}. {drink.name}\n{drink.price}원 / 재고 {drink.stock}"
            if drink.sold_out or drink.stock <= 0:
                text += "\n품절"
            button = tk.Button(
                self.drink_frame,
                text=text,
                width=18,
                height=4,
                state=state,
                command=lambda code=drink.drink_code: self.purchase(code),
            )
            button.grid(row=idx // 4, column=idx % 4, padx=5, pady=5)

    def insert_money(self, unit: int) -> None:
        try:
            amount = self.service.insert_money(unit)
            self.status_var.set(f"{unit}원 투입")
            self.amount_var.set(f"{amount}원")
        except Exception as exc:
            messagebox.showerror("화폐 투입 오류", str(exc))
        self.refresh()

    def purchase(self, drink_code: int) -> None:
        try:
            sale = self.service.purchase_drink(drink_code)
            messagebox.showinfo("구매 완료", f"{sale.drink_name} 구매 완료\n거스름돈: {sale.change}원")
            self.status_var.set("구매 완료")
        except Exception as exc:
            messagebox.showerror("구매 오류", str(exc))
        self.refresh()

    def return_money(self) -> None:
        try:
            change = self.service.return_money()
            total = sum(unit * count for unit, count in change.items())
            messagebox.showinfo("반환 완료", f"반환 금액: {total}원\n{change}")
        except Exception as exc:
            messagebox.showerror("반환 오류", str(exc))
        self.refresh()


def main() -> None:
    initialize_data()
    root = tk.Tk()
    VendingClientApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
