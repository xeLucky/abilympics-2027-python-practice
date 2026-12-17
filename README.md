# 2027 헬싱키 컴퓨터프로그래밍 훈련

Python · Tkinter · MariaDB로 CRUD를 연습하는 세 문제입니다. 제한 시간과 배점은 훈련용입니다.

| 순서 | 문제지 | 제한 시간 | 핵심 과제 |
| --- | --- | ---: | --- |
| 1 | [훈련실 비품 관리](exercises/01-equipment/problem.md) | 75분 | 단일 테이블 CRUD, 입력 검증, 검색과 필터 |
| 2 | [행사장 분실물 접수](exercises/02-lost-found/problem.md) | 100분 | 외래 키, JOIN, 날짜 검증, 복합 조회 |
| 3 | [행사 기념품 주문·재고 관리](exercises/03-orders/problem.md) | 140분 | 주문과 재고의 원자성, 변경과 취소, CSV |

## 1. 저장소 클론과 Python 확인

Git과 Tkinter가 포함된 Python 3.10 이상이 필요합니다. 터미널에서 저장소를 클론하고, Tkinter 테스트 창이 열리는지 확인하세요.

```sh
git clone https://github.com/xeLucky/abilympics-2027-python-practice.git
cd abilympics-2027-python-practice
python3 --version
python3 -m tkinter
```

Windows에서 `python3`가 인식되지 않으면 이 문서의 Python 명령에서 `python3`를 `py -3`으로 바꾸세요. 시작 코드와 정답 앱은 Python 표준 라이브러리를 사용하므로 `pip install`은 필요 없습니다.

## 2. MariaDB 준비

DB 기능을 구현하거나 정답을 실행하려면 **MariaDB 서버와 명령줄 클라이언트**를 설치하고 서버를 시작하세요. 시작 화면만 먼저 열려면 바로 3단계로 가도 됩니다.

- **macOS**에서 Homebrew를 사용한다면 `brew install mariadb`로 설치하고 `brew services start mariadb`로 서버를 시작합니다. [macOS 설치 안내](https://mariadb.com/docs/server/server-management/install-and-upgrade-mariadb/installing-mariadb/binary-packages/installing-mariadb-on-macos-using-homebrew)
- **Windows**에서는 MSI 설치 시 **Database instance**를 선택하고 MariaDB 서비스가 실행 중인지 확인합니다. [Windows 설치 안내](https://mariadb.com/docs/server/server-management/install-and-upgrade-mariadb/installing-mariadb/binary-packages/installing-mariadb-msi-packages-on-windows)
- **Linux**에서는 배포판에 맞는 MariaDB 서버와 클라이언트를 설치하고 서비스를 시작합니다. [Linux 설치 안내](https://mariadb.com/docs/server/mariadb-quickstart-guides/installing-mariadb-server-guide)

`mariadb --version`으로 클라이언트 설치를 확인하세요. `mariadb -e "SELECT 1"`이 성공하면 기본 접속을 그대로 사용할 수 있습니다. 계정이나 소켓 경로를 따로 지정해야 한다면, 클론한 폴더에 `db.local.cnf`를 만들어 새 컴퓨터의 접속 정보를 입력하세요. 아래는 로컬 TCP 접속 예시입니다.

```ini
[client]
host=127.0.0.1
port=3306
user=MariaDB_계정명
password="MariaDB_비밀번호"
```

설정 파일을 만들었다면 `mariadb --defaults-file=db.local.cnf -e "SELECT 1"`로 접속을 확인하세요. DB 데이터와 `db.local.cnf`는 각 컴퓨터에서 준비합니다. 소켓 접속과 권한 설정은 [오프라인 환경 설정](docs/offline-setup.md)을 참고하세요.

## 3. 블라인드 실습

1. 표에서 문제를 고르고 `problem.md`의 요구사항과 `data/`의 시작 CSV를 읽습니다.
2. 저장소 루트에서 시작 화면을 엽니다. 아래는 1번 예시입니다. 2번과 3번은 경로의 `01-equipment`를 `02-lost-found` 또는 `03-orders`로 바꾸세요.

   ```sh
   python3 exercises/01-equipment/starter/app.py
   ```

3. 타이머를 시작하고 `starter/app.py`에 기능을 구현합니다. 실습 DB 이름은 문제지에서 권장하는 `attempt_` 이름을 사용하세요.
4. 시간이 끝나면 문제지의 인수 사례를 실행하고 `rubric.md`로 채점합니다. 실패한 사례의 입력·기대 결과·실제 결과를 기록한 뒤 정답과 비교합니다.

## 4. 정답 화면 실행

<details>
<summary>정답 실행 안내</summary>

MariaDB 서버를 켜고, 저장소 루트에서 원하는 문제의 두 줄을 실행하세요. 첫 줄의 `--init`은 DB와 시작 데이터를 준비합니다. 둘째 줄은 Tkinter 창을 엽니다. 해당 컴퓨터에서 초기화가 끝난 뒤에는 둘째 줄만 실행하면 됩니다.

```sh
# 1번 · 훈련실 비품 관리
python3 exercises/01-equipment/solution/app.py --init --defaults-file db.local.cnf
python3 exercises/01-equipment/solution/app.py --defaults-file db.local.cnf

# 2번 · 행사장 분실물 접수
python3 exercises/02-lost-found/solution/app.py --init --defaults-file db.local.cnf
python3 exercises/02-lost-found/solution/app.py --defaults-file db.local.cnf

# 3번 · 행사 기념품 주문·재고 관리
python3 exercises/03-orders/solution/app.py --init --defaults-file db.local.cnf
python3 exercises/03-orders/solution/app.py --defaults-file db.local.cnf
```

- 기본 접속을 사용한다면 두 명령에서 `--defaults-file db.local.cnf`를 생략하세요.
- `mariadb --version`은 실행되는데 DB 연결 오류가 나면 서버 실행 상태와 `db.local.cnf`의 접속 정보를 확인하세요.
- 앱에서 **MariaDB 클라이언트를 찾을 수 없습니다**가 나오고 클라이언트가 PATH에 없다면, 설치된 `mariadb` 또는 `mariadb.exe`의 전체 경로를 두 명령 모두에 `--client "실행 파일 전체 경로"`로 지정하세요.

- [1번 비품 관리 정답](exercises/01-equipment/solution/README.md)
- [2번 분실물 접수 정답](exercises/02-lost-found/solution/README.md)
- [3번 주문·재고 정답](exercises/03-orders/solution/README.md)

세 정답은 exercises/_solution_support의 MariaDB 연결과 공통 UI 코드를 사용합니다. 정답을 실행할 때 저장소의 디렉터리 구조를 유지합니다.

</details>
