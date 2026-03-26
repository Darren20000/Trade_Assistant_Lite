from __future__ import annotations

import pandas as pd

from repositories.trade_log_repository import TradeLogRepository
from repositories.daily_signal_repository import DailySignalRepository
from utils.time_utils import today_str


class PositionService:
    def __init__(self) -> None:
        self.trade_repo = TradeLogRepository()
        self.signal_repo = DailySignalRepository()

    def current_positions(self) -> list[dict]:
        trades = pd.DataFrame(self.trade_repo.list_all())
        if trades.empty:
            return []
        trades["signed_qty"] = trades.apply(
            lambda x: x["quantity"] if x["action"] in ["买入", "加仓"] else -x["quantity"], axis=1
        )
        positions = []
        for symbol, g in trades.groupby("symbol"):
            qty = int(g["signed_qty"].sum())
            if qty <= 0:
                continue
            buy_df = g[g["action"].isin(["买入", "加仓"])]
            cost = float((buy_df["price"] * buy_df["quantity"]).sum() / buy_df["quantity"].sum()) if not buy_df.empty else 0
            latest_trade = g.iloc[0]
            stop_loss = latest_trade.get("stop_loss_price")
            take_profit = latest_trade.get("take_profit_price")
            positions.append(
                {
                    "symbol": symbol,
                    "name": latest_trade["name"],
                    "position_qty": qty,
                    "cost_price": cost,
                    "stop_loss_price": stop_loss,
                    "take_profit_price": take_profit,
                }
            )

        signal_map = {x["symbol"]: x for x in self.signal_repo.list_by_date(today_str())}
        enriched = []
        for p in positions:
            s = signal_map.get(p["symbol"], {})
            latest = s.get("latest_price", p["cost_price"])
            pnl_amount = (latest - p["cost_price"]) * p["position_qty"]
            pnl_ratio = (latest / p["cost_price"] - 1) if p["cost_price"] else 0
            sell_signal = "无"
            action = "继续持有"
            if p["stop_loss_price"] and latest < p["stop_loss_price"]:
                sell_signal, action = "止损", "卖出"
            elif pnl_ratio >= 0.12:
                sell_signal, action = "止盈", "减仓止盈"
            elif pnl_ratio >= 0.08:
                sell_signal, action = "止盈", "减仓止盈"
            elif s.get("total_score", 100) < 65:
                sell_signal, action = "趋势转弱", "卖出"

            enriched.append({
                **p,
                "latest_price": latest,
                "pnl_amount": pnl_amount,
                "pnl_ratio": pnl_ratio,
                "total_score": s.get("total_score"),
                "sell_signal": sell_signal,
                "action_label": action,
            })
        return enriched
