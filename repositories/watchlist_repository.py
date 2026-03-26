from __future__ import annotations

from database.db import get_connection


class WatchlistRepository:
    def list_all(self) -> list[dict]:
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM watchlist ORDER BY enabled DESC, priority ASC, updated_at DESC"
            ).fetchall()
        return [dict(r) for r in rows]

    def list_enabled(self) -> list[dict]:
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM watchlist WHERE enabled = 1 ORDER BY priority ASC, updated_at DESC"
            ).fetchall()
        return [dict(r) for r in rows]

    def upsert(self, symbol: str, name: str, sector: str, note: str, priority: int, enabled: int) -> None:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO watchlist(symbol,name,sector,note,priority,enabled)
                VALUES(?,?,?,?,?,?)
                ON CONFLICT(symbol) DO UPDATE SET
                  name=excluded.name,
                  sector=excluded.sector,
                  note=excluded.note,
                  priority=excluded.priority,
                  enabled=excluded.enabled,
                  updated_at=CURRENT_TIMESTAMP
                """,
                (symbol, name, sector, note, priority, enabled),
            )
            conn.commit()

    def delete(self, symbol: str) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM watchlist WHERE symbol = ?", (symbol,))
            conn.commit()
