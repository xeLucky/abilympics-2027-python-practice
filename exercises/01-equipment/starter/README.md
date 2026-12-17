# 훈련실 비품 관리 실습 코드

MariaDB 서버를 켜고, 저장소 루트에서 아래 명령을 실행합니다. `starter` 폴더로 이동한 뒤 `--init`을 한 번 실행해 테이블과 시작 데이터를 준비하고, 평소에는 `python3 app.py`로 실습 창을 엽니다.

```sh
cd exercises/01-equipment/starter
python3 app.py --init
python3 app.py
```

앱은 현재 터미널 위치와 관계없이 저장소 루트의 `db.local.cnf`를 찾습니다. 파일이 없으면 MariaDB 클라이언트의 기본 설정을 사용합니다. 다른 설정 파일은 `--defaults-file "설정 파일 경로"`로 지정할 수 있습니다. 클라이언트가 PATH에 없으면 `--client "실행 파일 경로"`를 사용하세요. [오프라인 환경 설정](../../../docs/offline-setup.md)

## DB와 CSV

- 실습 DB는 `attempt_equipment`이고 테이블은 `equipment`입니다. [schema.sql](schema.sql)
- `id`는 자동 증가 기본 키, `code`는 중복이 금지된 12자 이하 코드, `name`은 60자 이하 이름입니다. `category`는 전산·공구·기타, `quantity`는 0~9999 사이 정수입니다.
- `--init`은 [equipment.csv](../data/equipment.csv)를 읽어 헤더를 확인하고, `id`와 `quantity`를 정수로 변환해 한 트랜잭션으로 넣습니다. 초기화를 다시 실행해도 같은 번호나 코드의 기존 행은 덮어쓰지 않습니다.

## 읽어볼 코드

- [app.py](app.py)는 버튼과 행 선택을 처리합니다. 선택한 비품의 `id`를 수정·삭제에 전달합니다. 입력 오류나 코드 중복이면 입력을 보존하고, 저장에 성공하면 목록을 다시 조회합니다.
- [inventory.py](inventory.py)의 `validate()`는 공백을 제거하고 코드를 대문자로 통일합니다. `list_items()`는 코드·이름의 부분 검색과 분류 조건을 조합하고 번호 내림차순으로 반환합니다. 검색에는 `LOCATE()`를 사용하므로 `%`와 `_`도 입력한 문자 그대로 찾습니다.
- [공통 DB 코드](../../_solution_support/database.py)의 `sql_value()`는 문자열을 UTF-8 16진 리터럴로 변환합니다. 이름에 작은따옴표가 들어가도 값으로 저장됩니다.

[문제지](../problem.md)의 인수 사례를 실행하고 [채점표](../rubric.md)로 결과를 확인하세요.
