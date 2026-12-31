"""훈련실 비품 관리 실습 앱."""

import argparse
import csv
from pathlib import Path
import sys
import tkinter as tk
from tkinter import messagebox, ttk


STARTER_DIR = Path(__file__).resolve().parent
EXERCISES_DIR = STARTER_DIR.parents[1]
sys.path.insert(0, str(EXERCISES_DIR))

from _solution_support.database import Database, DatabaseError
from inventory import CATEGORIES, DATABASE_NAME, Inventory, initialize


class EquipmentWindow:
    def __init__(self, root, inventory):
        self.root = root
        self.inventory = inventory
        self.rows = {}
        root.title("훈련실 비품 관리")
        root.geometry("860x520")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)

        search_bar = ttk.Frame(root, padding=12)
        search_bar.grid(row=0, column=0, sticky="ew")
        ttk.Label(search_bar, text="검색어").pack(side="left")
        self.keyword = ttk.Entry(search_bar)
        self.keyword.pack(side="left", fill="x", expand=True, padx=8)
        self.keyword.bind("<Return>", self.refresh)
        ttk.Label(search_bar, text="분류").pack(side="left")
        self.category_filter = ttk.Combobox(
            search_bar, values=("전체", *CATEGORIES), state="readonly", width=8
        )
        self.category_filter.current(0)
        self.category_filter.pack(side="left", padx=8)
        self.category_filter.bind("<<ComboboxSelected>>", self.refresh)
        ttk.Button(search_bar, text="검색", command=self.refresh).pack(side="left")

        headings = ("번호", "비품 코드", "비품명", "분류", "수량")
        columns = ("id", "code", "name", "category", "quantity")
        self.table = ttk.Treeview(root, columns=columns, show="headings", selectmode="browse")
        for column, label in zip(columns, headings):
            self.table.heading(column, text=label)
            self.table.column(column, width=110)
        self.table.grid(row=1, column=0, sticky="nsew", padx=12)
        self.table.bind("<<TreeviewSelect>>", self.fill_form)

        self.status = tk.StringVar(root)
        ttk.Label(root, textvariable=self.status, wraplength=810).grid(
            row=2, column=0, sticky="ew", padx=12, pady=(4, 0)
        )

        form = ttk.LabelFrame(root, text="등록 및 수정", padding=8)
        form.grid(row=3, column=0, sticky="ew", padx=12, pady=8)
        self.inputs = []
        for index, label in enumerate(headings[1:]):
            form.columnconfigure(index, weight=1)
            ttk.Label(form, text=label).grid(row=0, column=index, sticky="w", padx=4)
            value = tk.StringVar(root)
            self.inputs.append(value)
            if label == "분류":
                field = ttk.Combobox(form, textvariable=value, values=CATEGORIES, state="readonly", width=16)
            else:
                field = ttk.Entry(form, textvariable=value, width=16)
            field.grid(row=1, column=index, sticky="ew", padx=4)

        actions = ttk.Frame(root, padding=(12, 0, 12, 12))
        actions.grid(row=4, column=0, sticky="w")
        for label, action in (
            ("입력 초기화", self.clear_form), ("등록", self.add),
            ("수정", self.update), ("삭제", self.delete),
        ):
            ttk.Button(actions, text=label, command=action).pack(side="left", padx=(0, 6))

        self.keyword.focus_set()
        self.refresh()

    def refresh(self, _event=None):
        category = "" if self.category_filter.get() == "전체" else self.category_filter.get()
        try:
            rows = self.inventory.list_items(self.keyword.get(), category)
        except DatabaseError as error:
            self.status.set(f"조회 실패 · {error}")
            return

        self.table.delete(*self.table.get_children())
        self.rows = {str(row[0]): row for row in rows}
        for item_id, row in self.rows.items():
            self.table.insert("", "end", iid=item_id, values=row)
        self.status.set(f"{len(rows)}건")

    def fill_form(self, _event):
        selection = self.table.selection()
        if selection:
            row = self.rows[selection[0]]
            for variable, value in zip(self.inputs, row[1:]):
                variable.set(value)

    def clear_form(self):
        self.table.selection_remove(*self.table.selection())
        for variable in self.inputs:
            variable.set("")

    def selected_id(self):
        selection = self.table.selection()
        if not selection:
            messagebox.showwarning("비품 선택", "목록에서 비품을 먼저 선택하세요.", parent=self.root)
            return None
        return int(selection[0])

    def add(self):
        values = [variable.get() for variable in self.inputs]
        self.save(self.inventory.add, values)

    def update(self):
        item_id = self.selected_id()
        if item_id is not None:
            values = [variable.get() for variable in self.inputs]
            self.save(self.inventory.update, item_id, values)

    def delete(self):
        item_id = self.selected_id()
        if item_id is None:
            return
        code = self.rows[str(item_id)][1]
        if messagebox.askyesno("삭제 확인", f"{code} 비품을 삭제할까요?", parent=self.root):
            self.save(self.inventory.delete, item_id)

    def save(self, action, *args):
        try:
            action(*args)
        except ValueError as error:
            messagebox.showerror("입력 오류", str(error), parent=self.root)
            return
        except DatabaseError as error:
            message = "이미 등록된 비품 코드입니다." if "ERROR 1062 " in str(error) else str(error)
            messagebox.showerror("저장 오류", message, parent=self.root)
            return

        self.clear_form()
        self.refresh()


def main():
    config_paths = (STARTER_DIR / "db.conf", EXERCISES_DIR.parent / "db.local.cnf", STARTER_DIR / "db.local.cnf")
    local_config = next((path for path in config_paths if path.is_file()), None)
    parser = argparse.ArgumentParser(description="훈련실 비품 관리 실습 앱")
    parser.add_argument("--init", action="store_true", help="실습 DB와 CSV 시작 데이터 준비")
    parser.add_argument(
        "--defaults-file",
        default=local_config,
        help="MariaDB [client] 접속 설정 파일 (기본: app.py 옆 db.conf 우선)",
    )
    parser.add_argument("--client", default="mariadb", help="MariaDB 명령줄 클라이언트 실행 파일")
    args = parser.parse_args()
    database = Database(DATABASE_NAME, args.client, args.defaults_file)
    if args.init:
        try:
            initialize(database)
        except (DatabaseError, OSError, ValueError, csv.Error) as error:
            parser.exit(1, f"{error}\n")
        print(f"{DATABASE_NAME} 준비 완료")
        return

    root = tk.Tk()
    EquipmentWindow(root, Inventory(database))
    root.mainloop()


if __name__ == "__main__":
    main()
