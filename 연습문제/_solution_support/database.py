"""Run MariaDB SQL through the local command-line client using the standard library."""

import json
from pathlib import Path
import subprocess


class DatabaseError(RuntimeError):
    pass


def sql_value(value):
    """Encode a value only. SQL identifiers and statement templates stay in code."""
    if type(value) is int:
        return str(value)
    if isinstance(value, str):
        encoded = value.encode("utf-8").hex()
        return f"CONVERT(X'{encoded}' USING utf8mb4) COLLATE utf8mb4_unicode_ci"
    raise TypeError(f"Unsupported SQL value type: {type(value).__name__}")


def parse_rows(output):
    # JSON_ARRAY produces one JSON value per row, including escaped tabs and newlines.
    return [json.loads(line) for line in output.split("\n") if line.strip()]


class Database:
    def __init__(self, name, client, defaults_file):
        self.name = name
        self.command = [client]
        if defaults_file:
            self.command.append(f"--defaults-file={Path(defaults_file).expanduser().resolve()}")
        self.command.extend([
            "--batch", "--raw", "--skip-column-names", "--binary-mode",
            "--skip-reconnect", "--default-character-set=utf8mb4", "--connect-timeout=3",
        ])

    def run(self, sql, select_database=True):
        command = self.command.copy()
        if select_database:
            command.append(f"--database={self.name}")
        try:
            result = subprocess.run(
                command, input=sql.encode("utf-8"), capture_output=True,
                timeout=8,
            )
        except FileNotFoundError as error:
            raise DatabaseError("MariaDB 클라이언트를 찾을 수 없습니다. --client로 경로를 지정하세요.") from error
        except subprocess.TimeoutExpired as error:
            raise DatabaseError("DB 응답 시간이 초과되었습니다. 다시 저장하기 전에 조회로 반영 여부를 확인하세요.") from error
        except OSError as error:
            raise DatabaseError(f"MariaDB 클라이언트를 실행할 수 없습니다. {error}") from error
        if result.returncode:
            raise DatabaseError(result.stderr.decode("utf-8", errors="replace").strip())
        return result.stdout.decode("utf-8")

    def rows(self, sql):
        return parse_rows(self.run(sql))
