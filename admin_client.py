from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, simpledialog

from service.admin_service import AdminService
from service.vending_service import VendingService
from storage.file_manager import initialize_data


class AdminClientApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("자판기 관리자")
        self.admin = AdminService()
        self.vending = VendingService()
        self.info = tk.Text(root, width=80, height=24)
        self.info.pack(padx=12, pady=8)

        buttons = tk.Frame(root, padx=12, pady=8)
        buttons.pack(fill="x")
        for text, command in [
            ("로그인", self.login),
            ("재고 조회", self.view_stock),
            ("재고 보충", self.add_stock),
            ("화폐 조회", self.view_money),
            ("수금", self.collect_money),
            ("가격 변경", self.update_price),
            ("이름 변경", self.update_name),
            ("매출 조회", self.view_sales),
            ("비밀번호 변경", self.change_password),
            ("로그아웃", self.logout),
        ]:
            tk.Button(buttons, text=text, command=command, width=10).pack(side="left", padx=2)

    def require_login(self) -> bool:
        if not self.admin.admin_mode:
            messagebox.showwarning("관리자 인증", "먼저 로그인하세요.")
            return False
        return True

    def print_info(self, text: str) -> None:
        self.info.delete("1.0", "end")
        self.info.insert("end", text)

    def login(self) -> None:
        password = simpledialog.askstring("로그인", "관리자 비밀번호", show="*")
        if password and self.admin.login(password):
            self.vending.set_admin_mode(True)
            messagebox.showinfo("로그인", "관리자 로그인 성공")
        else:
            messagebox.showerror("로그인", "비밀번호가 올바르지 않습니다.")

    def logout(self) -> None:
        self.admin.logout()
        self.vending.set_admin_mode(False)
        messagebox.showinfo("로그아웃", "관리자 모드를 종료했습니다.")

    def view_stock(self) -> None:
        if not self.require_login():
            return
        lines = ["음료 재고 현황"]
        for drink in self.admin.view_stock():
            status = "품절" if drink.sold_out or drink.stock <= 0 else "판매 가능"
            lines.append(f"{drink.drink_code}. {drink.name} / {drink.price}원 / 재고 {drink.stock} / {status}")
        self.print_info("\n".join(lines))

    def add_stock(self) -> None:
        if not self.require_login():
            return
        code = simpledialog.askinteger("재고 보충", "음료 코드")
        quantity = simpledialog.askinteger("재고 보충", "보충 수량")
        if code and quantity:
            try:
                self.admin.add_stock(code, quantity)
                self.view_stock()
            except Exception as exc:
                messagebox.showerror("재고 보충 오류", str(exc))

    def view_money(self) -> None:
        if not self.require_login():
            return
        money = self.admin.view_money()
        lines = ["자판기 화폐 현황", f"현재 투입 금액: {money.current_amount}원"]
        for unit, count in sorted(money.coins.items(), reverse=True):
            lines.append(f"{unit}원: {count}개")
        self.print_info("\n".join(lines))

    def collect_money(self) -> None:
        if not self.require_login():
            return
        collected = self.admin.collect_money()
        messagebox.showinfo("수금", f"{collected}원을 수금했습니다.")
        self.view_money()

    def update_price(self) -> None:
        if not self.require_login():
            return
        code = simpledialog.askinteger("가격 변경", "음료 코드")
        price = simpledialog.askinteger("가격 변경", "새 가격")
        if code and price:
            try:
                self.admin.update_price(code, price)
                self.view_stock()
            except Exception as exc:
                messagebox.showerror("가격 변경 오류", str(exc))

    def update_name(self) -> None:
        if not self.require_login():
            return
        code = simpledialog.askinteger("이름 변경", "음료 코드")
        name = simpledialog.askstring("이름 변경", "새 음료 이름")
        if code and name:
            try:
                self.admin.update_name(code, name)
                self.view_stock()
            except Exception as exc:
                messagebox.showerror("이름 변경 오류", str(exc))

    def view_sales(self) -> None:
        if not self.require_login():
            return
        sales = self.admin.view_sales()
        lines = [f"일별 매출: {sales['daily']}원", f"월별 매출: {sales['monthly']}원", "음료별 매출"]
        for name, amount in sales["drink"].items():
            lines.append(f"- {name}: {amount}원")
        self.print_info("\n".join(lines))

    def change_password(self) -> None:
        if not self.require_login():
            return
        password = simpledialog.askstring("비밀번호 변경", "새 비밀번호", show="*")
        if password:
            try:
                self.admin.change_password(password)
                messagebox.showinfo("비밀번호 변경", "비밀번호가 변경되었습니다.")
            except Exception as exc:
                messagebox.showerror("비밀번호 변경 오류", str(exc))


def main() -> None:
    initialize_data()
    root = tk.Tk()
    AdminClientApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
