from __future__ import annotations

from database.db import get_connection


class DailySignalRepository:
    def bulk_upsert(self, rows: list[dict]) -> None:
        if not rows:
            return
        sql = """
        INSERT INTO daily_signals(
          trade_date,symbol,name,latest_price,ma10,ma20,ma60,pct_change,volume_ratio,
          avg_turnover_20d,ret_5d,ret_20d,trend_score,strength_score,liquidity_score,
          risk_score,total_score,buy_signal,sell_signal,action_label,reason_text
        ) VALUES (
          :trade_date,:symbol,:name,:latest_price,:ma10,:ma20,:ma60,:pct_change,:volume_ratio,
          :avg_turnover_20d,:ret_5d,:ret_20d,:trend_score,:strength_score,:liquidity_score,
          :risk_score,:total_score,:buy_signal,:sell_signal,:action_label,:reason_text
        )
        ON CONFLICT(trade_date, symbol) DO UPDATE SET
          name=excluded.name,
          latest_price=excluded.latest_price,
          ma10=excluded.ma10,
          ma20=excluded.ma20,
          ma60=excluded.ma60,
          pct_change=excluded.pct_change,
          volume_ratio=excluded.volume_ratio,
          avg_turnover_20d=excluded.avg_turnover_20d,
          ret_5d=excluded.ret_5d,
          ret_20d=excluded.ret_20d,
          trend_score=excluded.trend_score,
          strength_score=excluded.strength_score,
          liquidity_score=excluded.liquidity_score,
          risk_score=excluded.risk_score,
          total_score=excluded.total_score,
          buy_signal=excluded.buy_signal,
          sell_signal=excluded.sell_signal,
          action_label=excluded.action_label,
          reason_text=excluded.reason_text,
          created_at=CURRENT_TIMESTAMP
        """
        with get_connection() as conn:
            conn.executemany(sql, rows)
            conn.commit()

    def list_by_date(self, trade_date: str) -> list[dict]:
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM daily_signals WHERE trade_date = ? ORDER BY total_score DESC", (trade_date,)
            ).fetchall()
        return [dict(r) for r in rows]
