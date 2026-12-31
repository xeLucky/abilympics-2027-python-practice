"""Seed a reference database from the exercise CSVs and open its window."""

import argparse
import csv

from .database import Database, DatabaseError, sql_value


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


def run(exercise, entrypoint, seeds):
    parser = argparse.ArgumentParser(description=exercise.title)
    parser.add_argument("--init", action="store_true", help="연습 DB와 CSV 시작 데이터 준비")
    parser.add_argument("--client", default="mariadb", help="MariaDB 명령줄 클라이언트 실행 파일")
    parser.add_argument("--defaults-file", help="MariaDB [client] 접속 설정 파일")
    args = parser.parse_args()
    database = Database(f"practice_{exercise.key}", args.client, args.defaults_file)
    if args.init:
        directory = entrypoint.resolve().parent
        try:
            inserts = seed_sql(directory.parent / "예제데이터", seeds)
            schema = (directory / "schema.sql").read_text(encoding="utf-8")
            database.run(schema, select_database=False)
            database.run(inserts)
        except (DatabaseError, OSError, ValueError, csv.Error) as error:
            parser.exit(1, f"{error}\n")
        print(f"{database.name} 준비 완료")
        return

    import tkinter as tk
    from tkinter import messagebox

    from .gui import PracticeWindow

    root = tk.Tk()
    try:
        PracticeWindow(root, database, exercise)
    except DatabaseError as error:
        messagebox.showerror("데이터베이스 연결 오류", str(error), parent=root)
        root.destroy()
        raise SystemExit(1) from error
    root.mainloop()
