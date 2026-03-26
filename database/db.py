from __future__ import annotations

import sqlite3
from pathlib import Path

from config.settings import DB_PATH, BASE_DIR


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    schema_path = BASE_DIR / "database" / "schema.sql"
    with schema_path.open("r", encoding="utf-8") as f, get_connection() as conn:
        conn.executescript(f.read())
        conn.commit()
