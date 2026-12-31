"""Input validation and MariaDB queries for the equipment exercise."""

from pathlib import Path
import re

from _solution_support.database import sql_value
from _solution_support.fields import filtered_sql, integer, one_of, required
from _solution_support.runner import seed_sql


DATABASE_NAME = "attempt_equipment"
CATEGORIES = ("전산", "공구", "기타")
CSV_FIELDS = (("id", int), ("code", str), ("name", str), ("category", str), ("quantity", int))


def initialize(database):
    directory = Path(__file__).resolve().parent
    inserts = seed_sql(directory.parent / "예제데이터", (("equipment", CSV_FIELDS),))
    schema = (directory / "schema.sql").read_text(encoding="utf-8")
    database.run(schema, select_database=False)
    database.run(inserts)


def validate(values):
    code, name, category, quantity = (value.strip() for value in values)
    if re.fullmatch(r"[a-zA-Z0-9-]{3,12}", code) is None:
        raise ValueError("비품 코드는 영문, 숫자, 하이픈으로 3~12자를 입력하세요.")
    return (
        code.upper(),
        required(name, "비품명", 60),
        one_of(category, CATEGORIES, "분류"),
        integer(quantity, "수량", 0, 9999),
    )


class Inventory:
    def __init__(self, database):
        self.database = database

    def list_items(self, keyword, category):
        where = filtered_sql(("code", "name"), keyword.strip(), ("category", category))
        return self.database.rows(
            "SELECT JSON_ARRAY(id, code, name, category, quantity) "
            f"FROM equipment{where} ORDER BY id DESC"
        )

    def add(self, values):
        data = ", ".join(sql_value(value) for value in validate(values))
        self.database.run(f"INSERT INTO equipment (code, name, category, quantity) VALUES ({data})")

    def update(self, item_id, values):
        code, name, category, quantity = (sql_value(value) for value in validate(values))
        self.database.run(
            f"UPDATE equipment SET code={code}, name={name}, category={category}, quantity={quantity} "
            f"WHERE id={sql_value(item_id)}"
        )

    def delete(self, item_id):
        self.database.run(f"DELETE FROM equipment WHERE id={sql_value(item_id)}")
