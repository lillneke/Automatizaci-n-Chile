from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from typing import Any, Iterator


def database_url() -> str:
    url = os.getenv("DATABASE_URL", "").strip()
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    return url


def is_postgres() -> bool:
    return database_url().startswith("postgresql://")


def sqlite_path() -> str:
    return os.getenv("LEADS_DB_PATH", "/tmp/aysen_turismo.db")


class _CursorWrap:
    def __init__(self, cur: Any, pg: bool) -> None:
        self._cur = cur
        self._pg = pg

    def execute(self, sql: str, params: tuple[Any, ...] | list[Any] = ()) -> "_CursorWrap":
        q = sql
        if self._pg:
            q = q.replace("INTEGER PRIMARY KEY AUTOINCREMENT", "SERIAL PRIMARY KEY")
            q = q.replace("?", "%s")
        self._cur.execute(q, params)
        return self

    def fetchone(self) -> Any:
        return self._cur.fetchone()

    def fetchall(self) -> list[Any]:
        return self._cur.fetchall()

    @property
    def rowcount(self) -> int:
        return int(self._cur.rowcount)


class _ConnWrap:
    def __init__(self, conn: Any, pg: bool) -> None:
        self._conn = conn
        self._pg = pg

    def execute(self, sql: str, params: tuple[Any, ...] | list[Any] = ()) -> _CursorWrap:
        cur = _CursorWrap(self._conn.cursor(), self._pg)
        return cur.execute(sql, params)


@contextmanager
def get_conn() -> Iterator[_ConnWrap]:
    if is_postgres():
        import psycopg
        conn = psycopg.connect(database_url())
        try:
            yield _ConnWrap(conn, True)
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    else:
        conn = sqlite3.connect(sqlite_path())
        try:
            yield _ConnWrap(conn, False)
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
