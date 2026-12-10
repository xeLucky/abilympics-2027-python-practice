# 오프라인 환경 설정

Python 3.10 이상과 Tkinter가 포함된 Python 배포판, 로컬 MariaDB 서버 및 명령줄 클라이언트가 필요합니다. 샘플 코드와 정답은 Python 표준 라이브러리를 사용하므로 pip 설치 단계가 없습니다.

~~~sh
python3 --version
python3 -m tkinter
mariadb --version
~~~

Windows에서는 Python 설치 방식에 따라 python3 대신 py -3을 사용합니다. 명령줄 클라이언트가 PATH에 없으면 정답을 실행할 때 --client에 실행 파일 경로를 지정합니다.

## MariaDB 접속 설정

기본 접속으로 인증되지 않으면 저장소 루트에 db.local.cnf를 만들고 접속 정보를 입력합니다. db.local.cnf는 Git에서 제외됩니다.

~~~ini
[client]
host=127.0.0.1
port=3306
user=계정명
password="비밀번호"
~~~

소켓 인증 환경에서는 host와 port 대신 socket 경로를 설정합니다. 정답을 초기화하는 계정에는 연습 DB 생성과 테이블 쓰기 권한이 필요하며, 3번은 트리거 생성 권한도 필요합니다.

저장소 루트에서 1번 정답을 실행하는 예입니다.

~~~sh
python3 exercises/01-equipment/solution/app.py --init --defaults-file db.local.cnf
python3 exercises/01-equipment/solution/app.py --defaults-file db.local.cnf
~~~

기본 MariaDB 접속 설정을 사용하면 --defaults-file과 그 뒤의 파일명을 생략합니다. --init은 스키마를 적용하고 빠진 시작 행을 추가하며, 기존 행의 값은 유지합니다. 실습용 DB 이름은 각 문제지에서 확인할 수 있습니다.
