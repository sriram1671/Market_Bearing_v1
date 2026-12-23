import re

from app.core.exceptions import QueryRejected

_FORBIDDEN = re.compile(
    r"\b(INSERT|UPDATE|DELETE|MERGE|COPY|PUT|GET|CALL|CREATE|ALTER|DROP|"
    r"GRANT|REVOKE|UNDROP|TRUNCATE|EXECUTE|USE|CLONE)\b",
    re.IGNORECASE,
)
_LEADING = re.compile(r"^(SELECT|WITH)\b", re.IGNORECASE)
_COMMENT = re.compile(r"/\*.*?\*/|--[^\n]*", re.DOTALL)


def assert_readonly_select(sql: str) -> str:
    if sql is None or not str(sql).strip():
        raise QueryRejected("SQL is empty")
    stripped = _COMMENT.sub(" ", sql).strip()
    if stripped.endswith(";"):
        stripped = stripped[:-1].strip()
    if ";" in stripped:
        raise QueryRejected("Only one statement is allowed")
    if not _LEADING.match(stripped):
        raise QueryRejected("Only SELECT or WITH ... SELECT is allowed")
    if _FORBIDDEN.search(stripped):
        raise QueryRejected("Statement is not read-only")
    if re.search(r"INFORMATION_SCHEMA", stripped, re.IGNORECASE):
        raise QueryRejected("Query MANPOWER_REVELIO_PROD.MANPOWER tables only")
    return stripped
