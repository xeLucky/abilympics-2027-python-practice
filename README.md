# 2027 헬싱키 컴퓨터프로그래밍 훈련

Python · Tkinter · MariaDB로 CRUD를 연습하는 세 문제입니다. 제한 시간과 배점은 훈련용입니다.

| 순서 | 문제지 | 제한 시간 | 핵심 과제 |
| --- | --- | ---: | --- |
| 1 | [훈련실 비품 관리](exercises/01-equipment/problem.md) | 75분 | 단일 테이블 CRUD, 입력 검증, 검색과 필터 |
| 2 | [행사장 분실물 접수](exercises/02-lost-found/problem.md) | 100분 | 외래 키, JOIN, 날짜 검증, 복합 조회 |
| 3 | [행사 기념품 주문·재고 관리](exercises/03-orders/problem.md) | 140분 | 주문과 재고의 원자성, 변경과 취소, CSV |

## 블라인드 실습

1. [오프라인 환경 설정](docs/offline-setup.md)을 확인한 뒤 타이머를 시작합니다.
2. 문제 폴더의 문제지와 시작 CSV로 직접 구현합니다. 화면 뼈대를 활용하려면 같은 폴더의 starter를 엽니다.
3. 시간이 끝나면 구현을 멈추고 인수 사례를 실행합니다. rubric.md의 부분점수 기준으로 채점하고, 실패한 사례의 입력·기대 결과·실제 결과를 기록합니다.
4. 채점 후 다음 목록을 펼쳐 정답을 실행하고 구현을 비교합니다.

<details>
<summary>정답 실행 안내</summary>

- [1번 비품 관리 정답](exercises/01-equipment/solution/README.md)
- [2번 분실물 접수 정답](exercises/02-lost-found/solution/README.md)
- [3번 주문·재고 정답](exercises/03-orders/solution/README.md)

세 정답은 exercises/_solution_support의 MariaDB 연결과 공통 UI 코드를 사용합니다. 정답을 실행할 때 저장소의 디렉터리 구조를 유지합니다.

</details>
