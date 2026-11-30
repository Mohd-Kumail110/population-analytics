import sqlite3
from pathlib import Path
from fastapi import Request
from app.core.indicators import INDICATORS

SCHEMA = Path(__file__).with_name("schema.sql")


def connect(path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = connect(path)
    with conn:
        conn.executescript(SCHEMA.read_text())
        conn.executemany("INSERT OR IGNORE INTO indicators(code, name, unit) VALUES (?,?,?)",
                         [(c, m["name"], m["unit"]) for c, m in INDICATORS.items()])
    conn.close()


def get_db(request: Request):
    """FastAPI dependency: one connection per request, always closed."""
    conn = connect(request.app.state.settings.database_path)
    try:
        yield conn
    finally:
        conn.close()
