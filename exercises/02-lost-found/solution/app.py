"""Reference solution and entry point."""

from pathlib import Path
import sys
from datetime import date
import re


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from _solution_support.fields import Field, integer, one_of, required
from _solution_support.runner import run


class LostFound:
    key = "lost_found"
    title = "행사장 분실물 접수"
    table = "lost_items"
    filter_options = ("보관 중", "반환 완료")
    fields = (
        Field("물품명"),
        Field("발견 장소", lookup="SELECT JSON_ARRAY(id, name) FROM venues ORDER BY id"),
        Field("발견일 (YYYY-MM-DD)"),
        Field("상태", filter_options),
    )
    headings = ("번호", "물품명", "발견 장소", "발견일", "상태")
    columns = ("title", "venue_id", "found_on", "status")
    search_label = "물품명 또는 장소명"
    search_columns = ("i.title", "v.name")
    filter_column = "i.status"
    filter_label = "상태"
    row_sql = (
        "SELECT JSON_ARRAY(i.id, i.title, v.name, DATE_FORMAT(i.found_on, '%Y-%m-%d'),"
        " i.status, i.venue_id) FROM lost_items AS i JOIN venues AS v ON v.id = i.venue_id"
    )
    order = "i.found_on DESC, i.id DESC"
    value_positions = (1, 5, 3, 4)
    display_positions = (0, 1, 2, 3, 4)

    @staticmethod
    def validate(values):
        title, venue, found_on, status = (value.strip() for value in values)
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", found_on):
            raise ValueError("발견일을 YYYY-MM-DD 형식으로 입력하세요.")
        try:
            when = date.fromisoformat(found_on)
        except ValueError as error:
            raise ValueError("발견일에 실제 달력 날짜를 입력하세요.") from error
        if when.year < 1000:
            raise ValueError("발견일의 연도는 1000 이상이어야 합니다.")
        return (required(title, "물품명", 80), integer(venue, "장소 번호", 1, 2147483647),
                when.isoformat(), one_of(status, LostFound.filter_options, "상태"))


if __name__ == "__main__":
    run(LostFound(), Path(__file__), seeds=(
        ('venues', (('id', int), ('name', str))),
        ('lost_items', (('id', int), ('title', str), ('venue_id', int), ('found_on', str), ('status', str))),
    ))
