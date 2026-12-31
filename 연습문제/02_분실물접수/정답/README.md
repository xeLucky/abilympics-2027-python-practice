# 행사장 분실물 센터 · 정답

처음에는 직원 회원가입 후 로그인하세요. 계정은 실습과 공유하지 않습니다. 이 폴더의 모듈만 사용합니다.

사용 DB: **practice_lost_found**

Python 3.10 이상(Tkinter 포함)과 MariaDB 서버, PATH에 등록된 mariadb 클라이언트가 필요합니다. 이 폴더에서 다음 명령을 실행하세요.

~~~powershell
py -3 app.py --init
py -3 app.py
~~~

첫 명령은 [schema.sql](schema.sql)을 적용하고 [venues.csv](venues.csv), [lost_items.csv](lost_items.csv) 순으로 누락된 행을 추가합니다. 기존 행은 덮어쓰지 않습니다. 평소에는 두 번째 명령만 실행하세요.

접속 정보는 이 폴더의 db.local.cnf를 자동으로 읽습니다. 다른 컴퓨터에서는 [설정 예시](db.local.cnf.example)를 db.local.cnf로 복사하고 계정을 입력하세요. 실제 설정 파일은 Git에서 제외되며, 다른 사람에게 폴더를 전달할 때는 빼세요. 다른 설정 파일은 --defaults-file, 클라이언트 경로는 --client로 지정할 수 있습니다.