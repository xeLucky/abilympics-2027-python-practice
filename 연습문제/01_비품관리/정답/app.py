"""Reference solution and entry point."""

from pathlib import Path
import sys
import re


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from _solution_support.fields import Field, integer, one_of, required
from _solution_support.runner import run


class Inventory:
    key = "equipment"
    title = "훈련실 비품 관리"
    table = "equipment"
    fields = (Field("비품 코드"), Field("비품명"), Field("분류", ("전산", "공구", "기타")), Field("수량"))
    headings = ("번호", "비품 코드", "비품명", "분류", "수량")
    columns = ("code", "name", "category", "quantity")
    search_label = "코드 또는 비품명"
    search_columns = ("code", "name")
    filter_column = "category"
    filter_label = "분류"
    filter_options = fields[2].choices
    row_sql = "SELECT JSON_ARRAY(id, code, name, category, quantity) FROM equipment"
    order = "id DESC"
    value_positions = (1, 2, 3, 4)
    display_positions = (0, 1, 2, 3, 4)

    @staticmethod
    def validate(values):
        code, name, category, quantity = (value.strip() for value in values)
        if not re.fullmatch(r"[A-Z0-9-]{3,12}", code.upper(), flags=re.ASCII) or not code.isascii():
            raise ValueError("비품 코드는 영문, 숫자, 하이픈으로 3~12자를 입력하세요.")
        return (code.upper(), required(name, "비품명", 60),
                one_of(category, Inventory.filter_options, "분류"), integer(quantity, "수량", 0, 9999))


if __name__ == "__main__":
    run(Inventory(), Path(__file__), seeds=(
        ('equipment', (('id', int), ('code', str), ('name', str), ('category', str), ('quantity', int))),
    ))
