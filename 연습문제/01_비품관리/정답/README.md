# 훈련실 비품 관리 정답

[오프라인 환경 설정](../../../docs/offline-setup.md)에서 MariaDB 서버와 클라이언트를 준비합니다. 이 폴더에서 아래 명령을 실행합니다.

~~~sh
python3 app.py --init
python3 app.py
~~~

접속 설정 파일이 있다면 두 명령에 모두 --defaults-file과 파일의 경로를 지정합니다. 명령줄 클라이언트 경로를 직접 지정하려면 --client를 사용합니다.

--init은 [schema.sql](schema.sql)을 적용하고 [시작 CSV](../예제데이터/)에서 데이터를 가져옵니다. 기존 행의 값은 유지하며, 빠진 시작 행은 추가합니다.
정답 DB 이름은 practice_equipment입니다.

등록과 수정 전에 코드를 대문자로 정규화합니다. MariaDB의 고유 제약으로 중복을 방지하고, 목록을 갱신할 때 검색과 분류를 함께 적용합니다.
