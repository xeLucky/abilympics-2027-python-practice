import tkinter as tk
from tkinter import ttk, messagebox
from database import DatabaseError
from fields import Service

NAVY, INK, MUTED = "#122c40", "#17364a", "#536e80"
TEAL, MINT, PAPER, WHITE = "#006b60", "#d8f5eb", "#f1f5f8", "#ffffff"
FONT = "맑은 고딕"


def box(parent, bg=WHITE, pad=0, **layout):
    frame = tk.Frame(parent, bg=bg, padx=pad, pady=pad)
    frame.pack(**layout)
    return frame


def label(parent, text, size=10, color=INK, bold=False, **layout):
    widget = tk.Label(parent, text=text, bg=parent["bg"], fg=color, anchor="w",
                      font=(FONT, size, "bold" if bold else "normal"), justify="left", wraplength=650)
    widget.pack(**(layout or {"anchor": "w"}))
    return widget


def button(parent, text, action, bg=TEAL, fg=WHITE, **layout):
    widget = tk.Button(parent, text=text, command=action, bg=bg, fg=fg, relief="flat",
                       activebackground=MINT, activeforeground=INK, cursor="hand2",
                       font=(FONT, 10, "bold"), bd=0, padx=16, pady=9)
    widget.pack(**(layout or {"anchor": "w"}))
    return widget


def field(parent, title, value="", secret=False, options=None):
    label(parent, title, 10, MUTED, True, anchor="w", pady=(10, 4))
    if options is None:
        entry = tk.Entry(parent, font=(FONT, 11), relief="flat", bg=PAPER, show="●" if secret else "")
        entry.insert(0, value)
    else:
        entry = ttk.Combobox(parent, values=options, state="readonly", font=(FONT, 11))
        entry.set(value)
    entry.pack(fill="x", ipady=6)
    return entry


class Desk:
    def __init__(self, root, db):
        self.root = root
        self.service = Service(db)
        root.title("행사장 분실물 관리")
        root.geometry("1060x690")
        root.minsize(980, 660)
        root.report_callback_exception = self.error
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("Treeview", font=(FONT, 10), rowheight=42, borderwidth=0, background=WHITE)
        style.configure("Treeview.Heading", font=(FONT, 10, "bold"), background="#e3ebf1",
                        foreground=INK, padding=9, relief="flat")
        style.map("Treeview", background=[("selected", TEAL)], foreground=[("selected", WHITE)])
        self.auth()

    def error(self, kind, error, trace):
        if isinstance(error, (ValueError, DatabaseError)):
            messagebox.showerror("처리 안내", str(error), parent=self.root)
        else:
            tk.Tk.report_callback_exception(self.root, kind, error, trace)

    def clear(self):
        for child in self.root.winfo_children():
            child.destroy()

    def auth(self, signup=False, username=""):
        self.service.user = None
        self.filters = ("", "전체")
        self.sort_column = None
        self.descending = False
        self.clear()
        background = box(self.root, PAPER, fill="both", expand=True)
        card = box(background, WHITE, 32, expand=True)
        label(card, "직원 회원가입" if signup else "직원 로그인", 21, INK, True)
        user = field(card, "아이디", username)
        user.configure(width=32)
        if signup:
            name = field(card, "직원 이름")
        pw = field(card, "비밀번호", secret=True)
        if signup:
            confirm = field(card, "비밀번호 확인", secret=True)

        def submit():
            if signup:
                self.service.signup(user.get(), name.get(), pw.get(), confirm.get())
                self.auth(False, user.get().strip())
            else:
                self.service.login(user.get(), pw.get())
                self.home()

        (confirm if signup else pw).bind("<Return>", lambda e: submit())
        button(card, "가입하기" if signup else "로그인", submit, fill="x", pady=(22, 8))
        button(card, "로그인으로 돌아가기" if signup else "직원 회원가입",
               lambda: self.auth(not signup), PAPER, TEAL, fill="x")
        (pw if username else user).focus_set()

    def page(self, title, active):
        self.service.staff()
        self.clear()
        rail = box(self.root, NAVY, 18, side="left", fill="y")
        label(rail, "분실물 관리", 16, WHITE, True, anchor="w", pady=(0, 30))
        for i, (name, action) in enumerate([("현황판", self.home), ("분실물 조회", self.listing),
                                            ("새 물품 접수", self.form), ("내 접수 기록", self.mine)]):
            button(rail, name, action, TEAL if i == active else NAVY,
                   WHITE, fill="x", pady=3).configure(anchor="w", width=15)
        button(rail, "로그아웃", self.auth, "#24475e", side="bottom", fill="x")
        label(rail, self.service.user[1][:10] + " 님", 10, WHITE, True, side="bottom", pady=14)
        self.body = box(self.root, PAPER, 28, fill="both", expand=True)
        label(self.body, title, 19, INK, True, anchor="w", pady=(0, 18))

    def home(self):
        rows = self.service.items()
        self.page("보관 현황", 0)
        bar = box(self.body, PAPER, fill="x")
        held = sum(row[4] == "보관 중" for row in rows)
        for i, (name, count) in enumerate(zip(("전체", "보관 중", "반환 완료"), (len(rows), held, len(rows)-held))):
            tile = button(bar, f"{name}    {count}건", lambda n=name: self.listing("", n),
                          [NAVY, TEAL, MINT][i], INK if i == 2 else WHITE,
                          side="left", fill="both", expand=True, padx=(0, 8))
            tile.configure(font=(FONT, 15, "bold"), pady=24)
        line = box(self.body, PAPER, fill="x", pady=(26, 12))
        label(line, "최근 발견 물품", 14, INK, True, side="left")
        button(line, "새 물품 접수", self.form, side="right")
        self.table(rows[:5], self.home)

    def mine(self):
        rows = self.service.items(mine=True)
        self.page(f"내 접수 기록  ·  {len(rows)}건", 3)
        self.table(rows, self.mine)

    def listing(self, term=None, status=None, notice=""):
        if term is not None:
            self.filters = term, status
        rows = self.service.items(*self.filters)
        self.page("분실물 조회", 1)
        bar = box(self.body, WHITE, 14, fill="x")
        label(bar, "물품명 / 장소", 10, INK, side="left", padx=(0, 10))
        search = tk.Entry(bar, font=(FONT, 11), bg=PAPER, relief="flat", width=14)
        search.insert(0, self.filters[0])
        search.pack(side="left", fill="x", expand=True, ipady=7)
        combo = ttk.Combobox(bar, values=("전체", "보관 중", "반환 완료"), state="readonly", width=12)
        combo.set(self.filters[1])
        combo.pack(side="left", padx=10, ipady=5)

        def apply(event=None):
            self.listing(search.get().strip(), combo.get())

        search.bind("<Return>", apply)
        combo.bind("<<ComboboxSelected>>", apply)
        button(bar, "검색", apply, side="left")
        button(bar, "전체 조회", lambda: self.listing("", "전체"), PAPER, INK, side="left", padx=(8, 0))
        label(self.body, f"{notice}조회 결과 {len(rows)}건", 11, TEAL, True, anchor="w", pady=14)
        self.table(rows, self.listing, sortable=True)
        search.focus_set()

    def table(self, rows, back, sortable=False):
        if not rows:
            empty = box(self.body, WHITE, 30, fill="both", expand=True)
            label(empty, "표시할 물품이 없습니다.", 14, MUTED, True, expand=True)
            return
        foot = box(self.body, PAPER, side="bottom", fill="x", pady=(14, 0))
        panel = box(self.body, WHITE, fill="both", expand=True)
        tree = ttk.Treeview(panel, columns=list("abcde"), show="headings", selectmode="browse", height=5)
        scroll = ttk.Scrollbar(panel, command=tree.yview)
        scroll.pack(side="right", fill="y")
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(fill="both", expand=True)
        for key, name, width in zip("abcde", ("번호","물품명","발견 장소","발견일","상태"), (55,210,135,120,100)):
            tree.heading(key, text=name)
            tree.column(key, width=width, anchor="center")
        tree.tag_configure("보관 중", foreground=TEAL, background="#f1fbf8")
        tree.tag_configure("반환 완료", foreground=MUTED)
        for row in rows:
            tree.insert("", "end", iid=str(row[0]), values=row[:5], tags=(row[4],))

        def open_row(event=None):
            if tree.selection():
                self.detail(int(tree.selection()[0]), back)
            else:
                raise ValueError("먼저 물품을 선택하세요.")

        if sortable:
            headings = [tree.heading(key, "text") for key in "abcde"]

            def sort_rows(column=None):
                if column is not None:
                    self.descending = column == self.sort_column and not self.descending
                    self.sort_column = column
                index = self.sort_column
                for i, key in enumerate("abcde"):
                    arrow = (" ▼" if self.descending else " ▲") if i == index else ""
                    tree.heading(key, text=headings[i] + arrow)
                if index is None:
                    return

                def value(row):
                    # 번호는 숫자, ISO 날짜는 문자열 순서로 비교합니다.
                    return int(row[0]) if index == 0 else str(row[index]).casefold()

                for position, row in enumerate(sorted(rows, key=value, reverse=self.descending)):
                    tree.move(str(row[0]), "", position)
                tree.yview_moveto(0)

            for i, key in enumerate("abcde"):
                tree.heading(key, command=lambda col=i: sort_rows(col))
            sort_rows()

        def double_click(event):
            if tree.identify_region(event.x, event.y) == "cell":
                open_row()

        tree.bind("<Double-1>", double_click)
        tree.bind("<Return>", open_row)
        button(foot, "상세 보기", open_row, side="right")

    def detail(self, number, back):
        rows = self.service.items(number=number)
        if not rows:
            back()
            raise ValueError("이미 삭제된 접수입니다.")
        row = rows[0]
        self.page(f"접수 상세  #{number}", 3 if back == self.mine else 1)
        card = box(self.body, WHITE, 24, fill="x")
        label(card, row[4], 12, TEAL, True)
        label(card, row[1], 17, INK, True, anchor="w", pady=(4, 16))
        for name, value in zip(("발견 장소", "발견일", "접수 직원"), (row[2], row[3], row[5])):
            line = box(card, PAPER, 10, fill="x", pady=2)
            label(line, name, 10, MUTED, side="left", padx=(6, 36))
            label(line, value, 11, INK, True, side="left")
        actions = box(self.body, PAPER, fill="x", pady=18)
        button(actions, "돌아가기", back, WHITE, INK, side="left")

        def finish(delete):
            action = "삭제" if delete else "반환 완료"
            if messagebox.askyesno(action, f"#{number} {row[1]}\n{action} 처리하시겠습니까?", parent=self.root):
                self.service.finish(number, delete)
                back()

        if row[4] == "보관 중":
            button(actions, "반환 완료", lambda: finish(False), side="right")
            button(actions, "수정", lambda: self.form(row, back), NAVY, side="right", padx=8)
            button(actions, "삭제", lambda: finish(True), WHITE, "#a62d36", side="right")

    def form(self, row=None, back=None):
        places = self.service.venues()
        self.page("접수 수정" if row else "새 물품 접수", 1 if row else 2)
        card = box(self.body, WHITE, 24, fill="x")
        title = field(card, "물품명", row[1] if row else "")
        venue = field(card, "발견 장소", row[2] if row else "", options=list(places))
        day = field(card, "발견일   ·   YYYY-MM-DD", row[3] if row else "")
        actions = box(self.body, PAPER, fill="x", pady=18)

        def save():
            self.service.save(title.get(), venue.get(), day.get(), row[0] if row else None)
            if row:
                self.detail(row[0], back)
            else:
                self.mine()

        button(actions, "취소", lambda: self.detail(row[0], back) if row else self.home(), WHITE, INK, side="left")
        button(actions, "수정 저장" if row else "접수 등록", save, side="right")
        button(actions, "입력 초기화", lambda: self.form(row, back), WHITE, INK, side="right", padx=8)
        title.focus_set()
