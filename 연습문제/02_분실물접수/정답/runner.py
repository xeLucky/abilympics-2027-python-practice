"""Prepare local MariaDB and return the connection helper."""

import argparse
import csv

from database import Database, DatabaseError, sql_value


DB_NAME = 'practice_lost_found'
SEEDS = (
        ('venues', (('id', int), ('name', str))),
        ('lost_items', (('id', int), ('title', str), ('venue_id', int), ('found_on', str), ('status', str))),
    )

def seed_sql(data_dir, seeds):
    statements = ["START TRANSACTION;"]
    for table, fields in seeds:
        columns = tuple(name for name, _ in fields)
        path = data_dir / f"{table}.csv"
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream, strict=True)
            if next(reader, None) != list(columns):
                raise ValueError(f"{path.name}: CSV 열 이름이 예상과 다릅니다.")
            for row in reader:
                if len(row) != len(fields):
                    raise ValueError(f"{path.name} {reader.line_num}행: CSV 열 개수가 맞지 않습니다.")
                try:
                    values = [sql_value(convert(value)) for (_, convert), value in zip(fields, row)]
                except ValueError as error:
                    raise ValueError(f"{path.name} {reader.line_num}행: 숫자 값을 확인하세요.") from error
                statements.append(
                    f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({', '.join(values)}) "
                    "ON DUPLICATE KEY UPDATE id = id;"
                )
    statements.append("COMMIT;")
    return "\n".join(statements) + "\n"


def run(entrypoint):
    parser = argparse.ArgumentParser(description="행사장 분실물 접수")
    parser.add_argument("--init", action="store_true", help="연습 DB와 CSV 시작 데이터 준비")
    parser.add_argument("--client", default="mariadb", help="MariaDB 명령줄 클라이언트 실행 파일")
    parser.add_argument("--defaults-file", help="MariaDB [client] 접속 설정 파일")
    args = parser.parse_args()
    directory = entrypoint.resolve().parent
    config = directory / "db.local.cnf"
    database = Database(DB_NAME, args.client, args.defaults_file or (config if config.exists() else None))
    if args.init:

        try:
            inserts = seed_sql(directory, SEEDS)
            schema = (directory / "schema.sql").read_text(encoding="utf-8")
            database.run(schema, select_database=False)
            database.run(inserts)
        except (DatabaseError, OSError, ValueError, csv.Error) as error:
            parser.exit(1, f"{error}\n")
        print(f"{database.name} 준비 완료")
        return

    return database
