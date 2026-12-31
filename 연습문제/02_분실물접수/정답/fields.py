"""Staff accounts and lost property operations."""
from datetime import date
import hashlib
import hmac
import re
import secrets
from database import DatabaseError, sql_value as q


def digest(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 600000).hex()


class Service:
    def __init__(self, db):
        self.db = db
        self.user = None

    def signup(self, username, name, password, confirm):
        username, name = username.strip(), name.strip()
        if not re.fullmatch(r"[a-zA-Z0-9_]{4,24}", username):
            raise ValueError("아이디는 영문, 숫자, 밑줄 4~24자로 입력하세요.")
        if not 1 <= len(name) <= 30:
            raise ValueError("직원 이름을 1~30자로 입력하세요.")
        if len(password) < 8 or not password.strip() or password != confirm:
            raise ValueError("비밀번호는 공백만으로 구성할 수 없으며 8자 이상, 확인란과 동일해야 합니다.")
        salt = secrets.token_hex(16)
        values = ", ".join(map(q, (username, name, salt, digest(password, salt))))
        try:
            self.db.run(f"INSERT INTO members(username,display_name,salt,password_hash) VALUES ({values})")
        except DatabaseError as error:
            if "1062" in str(error):
                raise ValueError("이미 사용 중인 아이디입니다.") from error
            raise

    def login(self, username, password):
        self.user = None
        rows = self.db.rows("SELECT JSON_ARRAY(id,display_name,username,salt,password_hash) "
                            f"FROM members WHERE username={q(username.strip())}")
        if not rows or not hmac.compare_digest(digest(password, rows[0][3]), rows[0][4]):
            raise ValueError("아이디 또는 비밀번호를 확인하세요.")
        self.user = rows[0][:3]

    def staff(self):
        if not self.user:
            raise ValueError("로그인이 필요합니다.")
        return self.user[0]

    def venues(self):
        self.staff()
        return dict(self.db.rows("SELECT JSON_ARRAY(name,id) FROM venues ORDER BY id"))

    def items(self, keyword="", status="전체", mine=False, number=None):
        uid = self.staff()
        conditions = ["1=1"]
        if keyword.strip():
            term = q(keyword.strip())
            conditions.append(f"(LOCATE({term},i.title)>0 OR LOCATE({term},v.name)>0)")
        if status != "전체":
            conditions.append(f"i.status={q(status)}")
        if mine:
            conditions.append(f"i.registered_by={q(uid)}")
        if number is not None:
            conditions.append(f"i.id={q(number)}")
        return self.db.rows(
            "SELECT JSON_ARRAY(i.id,i.title,v.name,i.found_on,i.status,COALESCE(m.display_name,'초기 자료')) "
            "FROM lost_items i JOIN venues v ON i.venue_id=v.id "
            "LEFT JOIN members m ON m.id=i.registered_by WHERE " + " AND ".join(conditions)
            + " ORDER BY i.found_on DESC,i.id DESC")

    def save(self, title, venue, day, number=None):
        uid = self.staff()
        title, day = title.strip(), day.strip()
        if not 1 <= len(title) <= 80:
            raise ValueError("물품명을 1~80자로 입력하세요.")
        places = self.venues()
        if venue not in places:
            raise ValueError("발견 장소를 선택하세요.")
        if not re.fullmatch(r"[1-9][0-9]{3}-[0-9]{2}-[0-9]{2}", day):
            raise ValueError("발견일은 YYYY-MM-DD 형식으로 입력하세요. (1000년 이상)")
        try:
            date.fromisoformat(day)
        except ValueError:
            raise ValueError("실제 달력에 있는 날짜를 입력하세요.") from None
        values = f"title={q(title)},venue_id={q(places[venue])},found_on={q(day)}"
        if number is None:
            self.db.run(f"INSERT INTO lost_items SET {values},status='보관 중',registered_by={q(uid)}")
        else:
            self.change(f"UPDATE lost_items SET {values}", number)

    def change(self, statement, number):
        self.staff()
        result = self.db.rows(f"{statement} WHERE id={q(number)} AND status='보관 중'; SELECT JSON_ARRAY(ROW_COUNT())")
        if result != [[1]]:
            raise ValueError("변경된 내용이 없거나 처리할 수 없는 접수입니다. 다시 조회하세요.")

    def finish(self, number, delete=False):
        self.change("DELETE FROM lost_items" if delete else "UPDATE lost_items SET status='반환 완료'", number)