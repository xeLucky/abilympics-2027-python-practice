# 2번 분실물 관리 | Tkinter 정리

[문제지](../문제/README.md) · [화면](gui.py) · [DB 처리](fields.py)

## 실행 방법

사용 DB: **attempt_lost_found**

- Python 3.10 이상, Tkinter, MariaDB 서버 필요. 터미널에서 `mariadb`가 안 잡히면 PATH 확인.
- 실습 폴더에서 실행. 처음에만 `--init` 붙이기.

~~~powershell
py -3 app.py --init
py -3 app.py
~~~

`--init` : [테이블 생성](schema.sql) → [장소](venues.csv) → [분실물](lost_items.csv) 순서. 기존 데이터는 그대로 두고 없는 행만 추가.

접속 설정은 같은 폴더의 `db.local.cnf`. 다른 PC에선 [예시 파일](db.local.cnf.example)을 복사해서 계정 수정. 실제 설정 파일은 커밋하거나 공유하지 않기. 경로를 따로 지정할 땐 `--defaults-file`(설정 파일), `--client`(MariaDB 실행 파일).

## Tkinter 메모

- 위젯(컨트롤) = 버튼, 입력칸 등 화면에 보이는 것. 예: `title = tk.Entry(card)`
- 메서드 = 그 위젯에서 호출하는 함수. 예: `title.get()`으로 입력값 읽기

[창과 화면 전환](#창과-화면-전환) · [위젯](#위젯) · [배치](#배치) · [이벤트](#이벤트) · [목록](#목록) · [실습 함수](#실습-함수) · [실행 예제](#실행-예제)

### 창과 화면 전환

[app.py](app.py)에서 창 생성 → [gui.py](gui.py)의 `Desk`에서 로그인 화면 구성 → 이벤트 대기

```python
import tkinter as tk                 # 기본 위젯
from tkinter import ttk, messagebox  # 테마 위젯, 대화상자

# app.py에서 DB 준비가 끝난 뒤 실행되는 부분
root = tk.Tk()
Desk(root, db)
root.mainloop()
```

- `tk`는 tkinter의 별칭. `root`는 내가 만든 기본 창을 가리키는 변수.
- `self`는 현재 Desk 객체. 다른 메서드에서도 같은 창을 쓰려고 `self.root = root`로 저장.
- `mainloop()`는 클릭, 키 입력 등을 기다리면서 이벤트 처리. 처음에 한 번만 호출.

| 코드 | 역할 |
|---|---|
| `root.title("분실물 관리")` | 창 제목 변경 |
| `root.geometry("1060x690")` | 처음 열릴 때 너비 × 높이 지정 |
| `root.minsize(980, 660)` | 창을 줄일 수 있는 최소 크기 지정 |
| `root.winfo_children()` | 창 바로 아래에 있는 자식 위젯 목록 반환 |
| `child.destroy()` | 해당 위젯과 그 안의 자식 제거 |
| `root.destroy()` | 기본 창을 닫고 프로그램 종료 |
| `tk.Toplevel(root)` | 별도 창이 필요할 때 사용. 이 문제의 본문 전환에는 불필요 |

**화면 전환할 때 창을 새로 만들 필요 없음.** 조회 → 상세로 넘어갈 때도 `root`는 그대로. `self.page(...)` 안에서 `self.clear()`로 기존 메뉴와 본문을 지우고 다시 구성. 새 입력칸은 `self.body` 안에 배치.

```text
root
├─ rail                 왼쪽 메뉴
└─ self.body            현재 화면의 본문
   ├─ card              입력 영역
   │  ├─ Label          물품명
   │  └─ Entry          실제 입력칸
   └─ actions           버튼 영역
      ├─ Button         취소
      └─ Button         저장
```

**화면 지우기 전에 입력값부터 읽기.** 다시 조회할 때 필요한 검색 조건은 `self.filters`에 따로 보관.

### 위젯

첫 번째 인수는 부모 위젯. `tk.Frame(root)`는 창 안에, `tk.Label(card, ...)`는 카드 안에 들어감. 대소문자 주의: `tk.Label`, `messagebox`.

| 위젯 | 용도 | 자주 쓰는 코드 |
|---|---|---|
| `tk.Frame` | 입력칸이나 버튼을 한 영역에 묶기 | `card = tk.Frame(root, bg="white")` |
| `tk.Label` | 제목, 건수, 상태 표시 | `count.configure(text="조회 결과 3건")` |
| `tk.Entry` | 한 줄 입력 | `title.get()`, `title.focus_set()` |
| `tk.Button` | 클릭 시 함수 실행 | `tk.Button(card, text="저장", command=save)` |
| `ttk.Combobox` | 장소·상태 선택 | `venue.get()`, `venue.set("휴게실")` |
| `ttk.Treeview` | 여러 열을 가진 표 | `tree.insert(...)`, `tree.selection()` |
| `ttk.Scrollbar` | 긴 표 스크롤 | `command=tree.yview` |

**tk / ttk 차이**
- `tk`: `bg`(배경색), `fg`(글자색), `font`를 위젯에 직접 지정.
- `ttk`: 테마 사용. 표는 `ttk.Style`의 `configure()`로 기본 모양, `map()`으로 선택 색상 지정.

#### 입력값 읽기와 초기화

```python
title = tk.Entry(card)
title.pack(fill="x")
title.insert(0, "검은 우산")      # 맨 앞에 넣기
name = title.get().strip()       # 읽고 양끝 공백 제거
title.delete(0, tk.END)          # 처음부터 끝까지 지우기
title.focus_set()                # 키보드 입력 위치 이동

venue = ttk.Combobox(card, values=["안내 데스크", "휴게실"], state="readonly")
venue.pack(fill="x")
venue.current(0)                 # 첫 항목 선택
place = venue.get()              # "안내 데스크"
venue.set("")                    # 선택 해제
```

- 기존 값 바꿀 때는 `delete()` → `insert()` 순서. 바로 넣으면 원래 글자도 남음.
- `readonly`여도 미선택 상태는 가능. 저장 전에 빈 값 확인.
- `show="●"`는 화면에서만 가림. 비밀번호 해시는 [fields.py](fields.py)에서 처리.

#### 대화상자

| 코드 | 결과 |
|---|---|
| `messagebox.showinfo("완료", "등록했습니다.", parent=self.root)` | 처리 결과 안내 |
| `messagebox.showwarning("확인", "장소를 선택하세요.", parent=self.root)` | 입력 누락 경고 |
| `messagebox.showerror("오류", str(error), parent=self.root)` | 오류 내용 표시 |
| `messagebox.askyesno("삭제", "삭제할까요?", parent=self.root)` | 예는 True, 아니요는 False |

```python
# 버튼에 연결한 함수 안에서
if not messagebox.askyesno("삭제", f"{number}번을 삭제할까요?", parent=self.root):
    return
# 확인한 경우에만 아래에서 처리
```

`root.report_callback_exception = self.error`로 연결해 둔 상태. 버튼 처리 중 `ValueError`나 `DatabaseError`가 나면 오류 창이 뜸. 입력 오류일 때는 화면을 다시 그리지 말고 입력값 유지.

### 배치

위젯 생성과 배치는 별개. 여기서는 주로 `pack()` 사용.

| 옵션 | 의미 |
|---|---|
| `side="left"` / `"right"` | 부모의 왼쪽 / 오른쪽부터 배치 |
| `fill="x"` / `"y"` / `"both"` | 배정된 공간에서 가로 / 세로 / 양쪽으로 늘림 |
| `expand=True` | 부모의 남는 공간을 추가로 배정받음 |
| `padx=12, pady=(4, 10)` | 바깥 좌우 12, 위 4, 아래 10 여백 |
| `ipadx=6, ipady=4` | 위젯의 내부 크기를 늘림 |
| `anchor="w"` | 배정된 공간의 왼쪽에 정렬. e는 오른쪽, center는 가운데 |

```python
actions = tk.Frame(card)
actions.pack(fill="x", pady=10)
tk.Button(actions, text="취소", command=cancel).pack(side="left")
tk.Button(actions, text="저장", command=save).pack(side="right")
```

행·열에 맞춰 놓을 때는 `grid(row=0, column=1, sticky="ew")`. **같은 부모 안에서 pack과 grid 섞지 않기.** 바깥 Frame은 pack, 그 안의 입력칸은 grid로 배치해도 됨.

### 이벤트

| 연결 방식 | 의미 |
|---|---|
| `command=save` | 버튼을 누르면 인수 없이 호출 |
| `command=lambda: self.detail(number, back)` | 클릭할 때 인수를 전달하면서 호출 |
| `entry.bind("<Return>", search)` | Enter를 누르면 이벤트 객체를 전달 |
| `combo.bind("<<ComboboxSelected>>", search)` | 목록에서 항목을 선택할 때 호출 |
| `tree.bind("<Double-1>", open_row)` | 마우스 왼쪽 버튼을 두 번 클릭할 때 호출 |

```python
def search(event=None):           # 버튼과 Enter에서 함께 사용
    print(keyword.get())

keyword.bind("<Return>", search)
tk.Button(card, text="검색", command=search).pack()
```

- `command=save`는 클릭할 때 실행. `command=save()`는 버튼 만드는 순간 실행되니 주의.
- `back`은 이전 화면을 다시 그리는 함수. 취소 버튼에 연결할 땐 `command=back`, 저장 후 바로 돌아갈 땐 `back()`.
- 열마다 정렬 함수 연결할 때는 `lambda col=i: sort_rows(col)`로 현재 열 번호를 저장. 안 그러면 전부 마지막 열 기준으로 정렬됨.

### 목록

[gui.py](gui.py)의 `table()`에서는 접수 번호를 행 ID(`iid`)로 사용. 정렬해도 같은 물품을 찾을 수 있음.

```python
tree = ttk.Treeview(card, columns=("id", "title"), show="headings", selectmode="browse")
tree.heading("id", text="번호")
tree.heading("title", text="물품명")
tree.column("id", width=70, anchor="center")
tree.insert("", "end", iid="12", values=(12, "검은 우산"))
tree.pack(fill="both", expand=True)
```

| 메서드 | 용도 |
|---|---|
| `tree.selection()` | 선택한 행 ID의 튜플. 선택이 없으면 빈 튜플 |
| `tree.item(iid, "values")` | 해당 행에 표시된 값 읽기 |
| `tree.get_children()` | 현재 표의 최상위 행 ID를 표시 순서대로 가져오기 |
| `tree.heading(key, command=...)` | 열 제목 클릭 시 정렬 함수 연결 |
| `tree.move(iid, "", position)` | 기존 행의 표시 순서 변경 |
| `tree.identify_region(event.x, event.y)` | 셀과 열 제목을 구분해 잘못된 상세 이동 방지 |
| `tree.delete(iid)` | 화면에서만 행 제거. DB 삭제와는 별개 |

**행 순서 ≠ 접수 번호.** 먼저 `if tree.selection():`으로 선택 여부 확인 후 `int(tree.selection()[0])`으로 번호 가져오기.

### 실습 함수

[gui.py](gui.py)에 따로 만든 함수들. Tkinter 기본 함수 아님. **이미 내부에서 pack까지 하니까 한 번 더 호출하지 않기.**

| 함수 | 하는 일 |
|---|---|
| `box(parent, WHITE, 24, fill="x")` | 흰색 Frame을 만들고 안쪽 여백을 24로 지정 |
| `label(card, "접수 상세", 16, INK, True)` | 굵은 제목 표시 |
| `field(card, "물품명", "검은 우산")` | 라벨과 기본값이 있는 Entry를 만들고 입력칸 반환 |
| `field(card, "발견 장소", options=list(places))` | 라벨과 읽기 전용 Combobox를 만들고 선택칸 반환 |
| `button(actions, "취소", back, side="left")` | 버튼 생성과 클릭 함수 연결 |
| `self.page("새 물품 접수", 2)` | 공통 메뉴와 본문 생성. 2는 세 번째 메뉴를 뜻함 |
| `self.table(rows, self.mine)` | 목록을 표시하고 상세에서 돌아올 함수를 지정 |

`places = self.service.venues()` → 장소명이 키, 장소 번호가 값인 딕셔너리. 콤보박스에는 `list(places)`로 이름만 표시. 선택 여부 확인 후 `places[venue.get()]`으로 번호 찾기.

`self.service.items()`에서 가져온 한 행의 순서. 표에는 0~4만 표시하고 5는 상세 화면에서 사용.

| 인덱스 | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| 의미 | 접수 번호 | 물품명 | 장소명 | 발견일 | 상태 | 접수 직원 이름 |

### 실행 예제

입력값 확인용으로 따로 실행하는 예제. DB 연결 없이 테스트 가능. 기존 앱에 붙일 땐 `Tk()`와 `mainloop()` 중복 주의.

```python
import tkinter as tk
from tkinter import ttk, messagebox

root = tk.Tk()
root.title("물품 확인")
root.geometry("360x280")

card = tk.Frame(root, padx=20, pady=20)
card.pack(fill="both", expand=True)

tk.Label(card, text="물품명").pack(anchor="w")
title = tk.Entry(card)
title.pack(fill="x", pady=(0, 10))

tk.Label(card, text="발견 장소").pack(anchor="w")
venue = ttk.Combobox(card, values=["안내 데스크", "제1경기장", "휴게실"], state="readonly")
venue.pack(fill="x")

result = tk.Label(card, text="")
result.pack(pady=10)

def check(event=None):
    name = title.get().strip()
    place = venue.get()
    if not name or not place:
        messagebox.showwarning("확인", "물품명과 장소를 입력하세요.", parent=root)
        return
    if messagebox.askyesno("확인", f"{place}에서 발견한 {name}이 맞나요?", parent=root):
        result.configure(text=f"{name} · {place}")

tk.Button(card, text="확인", command=check).pack(fill="x")
root.bind("<Return>", check)
title.focus_set()
root.mainloop()
```

**주의:** `title = tk.Entry(card).pack()`으로 쓰면 `title`은 `None`. 나중에 `get()`을 쓸 거면 입력칸 생성과 배치를 두 줄로 나누기.
