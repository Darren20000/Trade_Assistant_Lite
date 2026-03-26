from __future__ import annotations

from database.db import get_connection


class DisciplineLogRepository:
    def create_many(self, rows: list[dict]) -> None:
        if not rows:
            return
        with get_connection() as conn:
            conn.executemany(
                """
                INSERT INTO discipline_log(trade_date,symbol,violation_type,severity,description)
                VALUES(:trade_date,:symbol,:violation_type,:severity,:description)
                """,
                rows,
            )
            conn.commit()

    def list_by_date(self, trade_date: str) -> list[dict]:
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM discipline_log WHERE trade_date = ? ORDER BY created_at DESC", (trade_date,)
            ).fetchall()
        return [dict(r) for r in rows]
