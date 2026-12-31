"""Shared Tkinter screen. Exercise-specific values and queries live in exercises.py."""

import csv
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .database import DatabaseError, sql_value
from .fields import filtered_sql


class PracticeWindow:
    def __init__(self, root, database, exercise):
        self.root = root
        self.database = database
        self.exercise = exercise
        self.selected_id = None
        self.rows = {}
        self.keyword = tk.StringVar(root)
        self.filter_value = tk.StringVar(root, "전체")
        self.status = tk.StringVar(root)
        self.values = [tk.StringVar(root) for field in exercise.fields]
        self.inputs = []
        self.options = [{} for field in exercise.fields]

        root.title(exercise.title)
        root.geometry("900x600")
        root.minsize(700, 480)
        self.build()
        self.refresh()

    def build(self):
        exercise = self.exercise
        container = ttk.Frame(self.root, padding=16)
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(1, weight=1)

        search = ttk.LabelFrame(container, text="조회", padding=8)
        search.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        search.columnconfigure(1, weight=1)
        ttk.Label(search, text=exercise.search_label).grid(row=0, column=0, padx=(0, 6))
        entry = ttk.Entry(search, textvariable=self.keyword)
        entry.grid(row=0, column=1, sticky="ew", padx=(0, 6))
        entry.bind("<Return>", lambda event: self.load())
        if exercise.filter_options:
            ttk.Label(search, text=exercise.filter_label).grid(
                row=0, column=2, padx=(0, 6))
            dropdown = ttk.Combobox(search, textvariable=self.filter_value, state="readonly",
                                    values=("전체", *exercise.filter_options), width=12)
            dropdown.grid(row=0, column=3, padx=(0, 6))
            dropdown.bind("<<ComboboxSelected>>", lambda event: self.load())
        ttk.Button(search, text="검색", command=self.load).grid(row=0, column=4, padx=(0, 6))
        ttk.Button(search, text="전체 조회", command=self.clear_search).grid(row=0, column=5)

        table = ttk.Frame(container)
        table.grid(row=1, column=0, sticky="nsew")
        table.rowconfigure(0, weight=1)
        table.columnconfigure(0, weight=1)
        columns = tuple(str(index) for index in range(len(exercise.headings)))
        self.tree = ttk.Treeview(table, columns=columns, show="headings", selectmode="browse")
        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scroll.set)
        for index, heading in enumerate(exercise.headings):
            self.tree.heading(columns[index], text=heading)
            self.tree.column(columns[index], width=100 if index else 52, anchor="w", stretch=bool(index))
        self.tree.bind("<<TreeviewSelect>>", self.select_row)

        form = ttk.LabelFrame(container, text="등록 및 수정", padding=8)
        form.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        for index, field in enumerate(exercise.fields):
            form.columnconfigure(index, weight=1)
            ttk.Label(form, text=field.label).grid(row=0, column=index, sticky="w", padx=4)
            if field.choices or field.lookup:
                widget = ttk.Combobox(form, textvariable=self.values[index], state="readonly",
                                      values=field.choices, width=13)
            else:
                widget = ttk.Entry(form, textvariable=self.values[index], width=13)
            widget.grid(row=1, column=index, sticky="ew", padx=4, pady=4)
            self.inputs.append(widget)

        actions = ttk.Frame(container)
        actions.grid(row=3, column=0, sticky="ew", pady=(10, 6))
        ttk.Button(actions, text="입력 초기화", command=self.new_record).pack(side="left", padx=(0, 6))
        self.add_button = ttk.Button(actions, text="등록", command=lambda: self.save(edit=False))
        self.add_button.pack(side="left", padx=(0, 6))
        self.edit_button = ttk.Button(actions, text="수정", command=lambda: self.save(edit=True))
        self.edit_button.pack(side="left", padx=(0, 6))
        delete_label = "주문 취소" if exercise.key == "orders" else "삭제"
        self.delete_button = ttk.Button(actions, text=delete_label, command=self.delete)
        self.delete_button.pack(side="left")
        if exercise.key == "orders":
            ttk.Button(actions, text="조회 결과 CSV 저장", command=self.export_csv).pack(side="right")
        ttk.Label(container, textvariable=self.status, wraplength=640).grid(row=4, column=0, sticky="w")
        entry.focus_set()

    def clear_search(self):
        self.keyword.set("")
        self.filter_value.set("전체")
        self.load()

    def load(self):
        try:
            self.refresh()
        except DatabaseError as error:
            self.show_error(error)

    def refresh(self):
        exercise = self.exercise
        selected = self.filter_value.get()
        where = filtered_sql(exercise.search_columns, self.keyword.get().strip(),
                             (exercise.filter_column, "" if selected == "전체" else selected))
        rows = self.database.rows(exercise.row_sql + where + f" ORDER BY {exercise.order}")
        lookups = {
            index: self.database.rows(field.lookup)
            for index, field in enumerate(exercise.fields) if field.lookup
        }
        for index, choices in lookups.items():
            self.options[index] = {f"{name} [{key}]": key for key, name in choices}
            self.inputs[index].configure(values=tuple(self.options[index]))

        self.rows = {str(row[0]): row for row in rows}
        for item in self.tree.get_children():
            self.tree.delete(item)
        for item, row in self.rows.items():
            self.tree.insert("", "end", iid=item, values=self.display_values(row))
        self.reset_form()
        self.status.set(f"조회 결과 {len(self.rows)}건")

    def display_values(self, row):
        return tuple(row[index] for index in self.exercise.display_positions)

    def set_selection_state(self):
        selected = self.selected_id is not None
        self.add_button.state(["disabled"] if selected else ["!disabled"])
        for button in (self.edit_button, self.delete_button):
            button.state(["!disabled"] if selected else ["disabled"])
        for field, widget in zip(self.exercise.fields, self.inputs):
            if field.fixed:
                widget.configure(state="disabled" if selected else "readonly")

    def reset_form(self):
        self.selected_id = None
        if self.tree.selection():
            self.tree.selection_remove(*self.tree.selection())
        for variable in self.values:
            variable.set("")
        self.set_selection_state()

    def new_record(self):
        self.reset_form()
        self.inputs[0].focus_set()
        self.status.set("새 항목을 입력하세요.")

    def select_row(self, event=None):
        selection = self.tree.selection()
        if not selection:
            return
        row = self.rows[selection[0]]
        self.selected_id = row[0]
        for index, position in enumerate(self.exercise.value_positions):
            value = row[position]
            if self.exercise.fields[index].lookup:
                value = next((label for label, key in self.options[index].items() if key == value), "")
            self.values[index].set(value)
        self.set_selection_state()
        self.status.set(f"{self.selected_id}번 항목 선택")

    def save(self, edit):
        if edit and self.selected_id is None:
            return
        if not edit and self.selected_id is not None:
            self.show_error("등록하려면 입력 초기화를 먼저 누르세요.")
            return
        exercise = self.exercise
        values = [value.get() for value in self.values]
        for index, field in enumerate(exercise.fields):
            if field.lookup:
                values[index] = str(self.options[index].get(values[index], ""))
        try:
            literals = [sql_value(value) for value in exercise.validate(values)]
        except ValueError as error:
            self.show_error(error)
            return

        if edit:
            assignments = ", ".join(
                f"{column} = {literal}"
                for field, column, literal in zip(exercise.fields, exercise.columns, literals)
                if not field.fixed
            )
            sql = f"UPDATE {exercise.table} SET {assignments} WHERE id = {sql_value(self.selected_id)}"
        else:
            columns = ", ".join(exercise.columns)
            sql = f"INSERT INTO {exercise.table} ({columns}) VALUES ({', '.join(literals)})"
        self.mutate(sql, "수정" if edit else "등록")

    def delete(self):
        if self.selected_id is None:
            return
        action = "주문 취소" if self.exercise.key == "orders" else "삭제"
        if messagebox.askyesno(action, f"{self.selected_id}번 항목을 {action}하시겠습니까?", parent=self.root):
            self.mutate(f"DELETE FROM {self.exercise.table} WHERE id = {sql_value(self.selected_id)}", action)

    def mutate(self, sql, action):
        try:
            self.database.run(sql)
        except DatabaseError as error:
            self.show_error(error)
            return
        try:
            self.refresh()
        except DatabaseError as error:
            self.reset_form()
            self.show_error(f"{action}은 완료되었습니다. 목록을 다시 조회하세요.\n{error}")
            return
        self.status.set(f"{action} 완료 · 조회 결과 {len(self.rows)}건")

    def show_error(self, error):
        text = str(error)
        if "INSUFFICIENT_STOCK" in text:
            text = "재고가 부족합니다. 주문과 재고는 변경되지 않았습니다."
        elif "ERROR 1062" in text and self.exercise.key == "equipment":
            text = "이미 사용 중인 비품 코드입니다."
        self.status.set(text.splitlines()[0] if text else "오류")
        messagebox.showerror("확인", text, parent=self.root)

    def export_csv(self):
        path = filedialog.asksaveasfilename(
            parent=self.root, defaultextension=".csv", filetypes=[("CSV", "*.csv")],
            initialfile="orders.csv",
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(self.exercise.headings)
                writer.writerows(self.display_values(row) for row in self.rows.values())
        except (OSError, csv.Error) as error:
            self.show_error(error)
            return
        self.status.set(f"CSV 저장 완료 · {len(self.rows)}건")
