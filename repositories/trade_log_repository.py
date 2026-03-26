from __future__ import annotations

from database.db import get_connection


class TradeLogRepository:
    def create(self, data: dict) -> None:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO trade_log(
                  trade_date,trade_time,symbol,name,action,price,quantity,is_planned,
                  stop_loss_price,take_profit_price,buy_reason,sell_reason,note
                ) VALUES(
                  :trade_date,:trade_time,:symbol,:name,:action,:price,:quantity,:is_planned,
                  :stop_loss_price,:take_profit_price,:buy_reason,:sell_reason,:note
                )
                """,
                data,
            )
            conn.commit()

    def list_by_date(self, trade_date: str) -> list[dict]:
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM trade_log WHERE trade_date = ? ORDER BY trade_time DESC", (trade_date,)
            ).fetchall()
        return [dict(r) for r in rows]

    def list_all(self) -> list[dict]:
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM trade_log ORDER BY trade_date DESC, trade_time DESC").fetchall()
        return [dict(r) for r in rows]
