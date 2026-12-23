from __future__ import annotations

import os
import queue
import re
import threading
from typing import Any

from app.core.config import Settings
from app.core.exceptions import NotConfigured
from app.repositories.sql_guard import assert_readonly_select


def _ident(name: str) -> str:
    if not name or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
        raise NotConfigured("Snowflake identifier is not allowed")
    return name


_gateways: dict[tuple[str, str, str, str, str], "LiveSnowflake"] = {}


def get_live_snowflake(settings: Settings) -> LiveSnowflake:
    """One Snowflake session per process. A new LiveSnowflake logs in again."""
    key = (
        settings.snowflake_account,
        settings.snowflake_user,
        settings.snowflake_warehouse,
        settings.snowflake_database,
        settings.snowflake_schema,
    )
    gateway = _gateways.get(key)
    if gateway is None:
        gateway = LiveSnowflake(settings)
        _gateways[key] = gateway
    return gateway


def _session_expired(exc: BaseException) -> bool:
    errno = getattr(exc, "errno", None)
    if errno in {250001, 250003, 390111, 390114, 390400}:
        return True
    text = str(exc).lower()
    return "connection is closed" in text or "session no longer exists" in text or "authentication token has expired" in text


class LiveSnowflake:
    data_source = "snowflake"

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._conn = None
        self._jobs: queue.Queue[tuple[str, queue.Queue[tuple[bool, Any]]]] = queue.Queue()
        self._worker = threading.Thread(target=self._run, name="snowflake-session", daemon=True)
        self._worker.start()

    def _run(self) -> None:
        # The browser login and the Snowflake connection must stay on one thread.
        # FastAPI runs each request on a different worker thread, and this driver
        # treats a connection used from another thread as closed and logs in again.
        while True:
            statement, done = self._jobs.get()
            try:
                done.put((True, self._execute(statement)))
            except Exception as exc:
                if not _session_expired(exc):
                    done.put((False, exc))
                    continue
                self._close()
                try:
                    done.put((True, self._execute(statement)))
                except Exception as retry_exc:
                    done.put((False, retry_exc))

    def _close(self) -> None:
        conn = self._conn
        self._conn = None
        if conn is None:
            return
        try:
            conn.close()
        except Exception:
            pass

    def _connect(self):
        if not self.settings.snowflake_account or not self.settings.snowflake_user:
            raise NotConfigured("Set SNOWFLAKE_ACCOUNT and SNOWFLAKE_USER, or SNOWFLAKE_MODE=mock")
        if self._conn is not None:
            return self._conn
        import snowflake.connector

        kwargs: dict[str, Any] = {
            "account": self.settings.snowflake_account,
            "user": self.settings.snowflake_user,
            "warehouse": self.settings.snowflake_warehouse or None,
            "role": self.settings.snowflake_role or None,
            "database": self.settings.snowflake_database,
            "schema": self.settings.snowflake_schema,
            "authenticator": self.settings.snowflake_authenticator,
            "client_session_keep_alive": True,
            "session_parameters": {"STATEMENT_TIMEOUT_IN_SECONDS": self.settings.statement_timeout_s},
        }
        if self.settings.snowflake_authenticator == "snowflake":
            kwargs["password"] = self.settings.snowflake_password
        if self.settings.browser:
            os.environ["BROWSER"] = self.settings.browser
        self._conn = snowflake.connector.connect(**{k: v for k, v in kwargs.items() if v is not None})
        return self._conn

    def _execute(self, statement: str) -> dict[str, Any]:
        cur = self._connect().cursor()
        try:
            cur.execute(statement)
            columns = [c[0] for c in cur.description] if cur.description else []
            rows = [{columns[i]: raw[i] for i in range(len(columns))} for raw in cur.fetchall()]
            return {"data_source": self.data_source, "columns": columns, "row_count": len(rows), "rows": rows, "sql": statement}
        finally:
            cur.close()

    def query(self, sql: str) -> dict[str, Any]:
        statement = assert_readonly_select(sql)
        if not re.search(r"\bLIMIT\s+\d+\s*$", statement, re.IGNORECASE):
            statement = f"{statement} LIMIT {self.settings.max_rows}"
        done: queue.Queue[tuple[bool, Any]] = queue.Queue(1)
        self._jobs.put((statement, done))
        ok, payload = done.get()
        if not ok:
            raise payload
        return payload

    def qualified(self, table: str) -> str:
        return ".".join(
            _ident(part)
            for part in (self.settings.snowflake_database, self.settings.snowflake_schema, table)
        )
