"""Tkinter starter for 행사 기념품 주문·재고 관리."""

import tkinter as tk
from tkinter import ttk


def main():
    root = tk.Tk()
    root.title('행사 기념품 주문·재고 관리')
    root.geometry("860x520")
    root.columnconfigure(0, weight=1)
    root.rowconfigure(1, weight=1)

    search_bar = ttk.Frame(root, padding=12)
    search_bar.grid(row=0, column=0, sticky="ew")
    ttk.Label(search_bar, text="검색어").pack(side="left")
    keyword = ttk.Entry(search_bar)
    keyword.pack(side="left", fill="x", expand=True, padx=8)
    ttk.Button(search_bar, text="검색").pack(side="left")

    headings = ('번호', '상품', '주문자', '주문 수량', '합계 (원)', '현재 재고')
    columns = tuple(str(index) for index in range(len(headings)))
    table = ttk.Treeview(root, columns=columns, show="headings", selectmode="browse")
    for column, label in zip(columns, headings):
        table.heading(column, text=label)
        table.column(column, width=110)
    table.grid(row=1, column=0, sticky="nsew", padx=12)

    form = ttk.LabelFrame(root, text="등록 및 수정", padding=8)
    form.grid(row=2, column=0, sticky="ew", padx=12, pady=8)
    inputs = {}
    for index, label in enumerate(('상품', '주문자', '주문 수량')):
        form.columnconfigure(index, weight=1)
        ttk.Label(form, text=label).grid(row=0, column=index, sticky="w", padx=4)
        value = tk.StringVar(root)
        ttk.Entry(form, textvariable=value, width=16).grid(row=1, column=index, sticky="ew", padx=4)
        inputs[label] = value

    actions = ttk.Frame(root, padding=(12, 0, 12, 12))
    actions.grid(row=3, column=0, sticky="w")
    for label in ('입력 초기화', '등록', '수정', '주문 취소', 'CSV 저장'):
        ttk.Button(actions, text=label).pack(side="left", padx=(0, 6))

    # 버튼의 command와 행 선택 이벤트에 직접 작성한 함수를 연결하세요.
    keyword.focus_set()
    root.mainloop()


if __name__ == "__main__":
    main()
