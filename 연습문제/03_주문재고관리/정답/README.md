# 행사 기념품 주문·재고 관리 정답

[오프라인 환경 설정](../../../docs/offline-setup.md)에서 MariaDB 서버와 클라이언트를 준비합니다. 이 폴더에서 아래 명령을 실행합니다.

~~~sh
python3 app.py --init
python3 app.py
~~~

접속 설정 파일이 있다면 두 명령에 모두 --defaults-file과 파일의 경로를 지정합니다. 명령줄 클라이언트 경로를 직접 지정하려면 --client를 사용합니다.

--init은 [schema.sql](schema.sql)을 적용하고 [시작 CSV](../예제데이터/)에서 데이터를 가져옵니다. 기존 행의 값은 유지하며, 빠진 시작 행은 추가합니다.
정답 DB 이름은 practice_orders입니다.

InnoDB 트리거가 INSERT·UPDATE·DELETE와 같은 문장 안에서 재고를 조정합니다. 주문 당시 단가를 저장하고, CSV에는 현재 목록에 표시된 행을 씁니다.
