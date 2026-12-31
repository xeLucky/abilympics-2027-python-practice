"""Shared input validation, field definitions, and search construction."""

from dataclasses import dataclass
import re

from .database import sql_value


def required(value, label, limit):
    if not 1 <= len(value) <= limit:
        raise ValueError(f"{label}에 1~{limit}자를 입력하세요.")
    return value


def integer(value, label, minimum, maximum):
    if not re.fullmatch(r"[0-9]{1,10}", value) or not minimum <= int(value) <= maximum:
        raise ValueError(f"{label}에 {minimum}~{maximum} 사이의 정수를 입력하세요.")
    return int(value)


def one_of(value, choices, label):
    if value not in choices:
        raise ValueError(f"{label}을(를) 선택하세요.")
    return value


def filtered_sql(columns, keyword, status):
    conditions = []
    if keyword:
        literal = sql_value(keyword)
        matches = [f"LOCATE({literal}, {column}) > 0" for column in columns]
        conditions.append("(" + " OR ".join(matches) + ")")
    column, selected = status
    if selected:
        conditions.append(f"{column} = {sql_value(selected)}")
    return " WHERE " + " AND ".join(conditions) if conditions else ""


@dataclass(frozen=True)
class Field:
    label: str
    choices: tuple = ()
    lookup: str = ""
    fixed: bool = False
