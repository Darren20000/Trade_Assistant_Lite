from __future__ import annotations

from dataclasses import dataclass

from config.settings import load_rules
from repositories.daily_signal_repository import DailySignalRepository
from repositories.watchlist_repository import WatchlistRepository
from providers.akshare_provider import AkshareProvider
from utils.indicators import add_indicators
from utils.time_utils import today_str


@dataclass
class ScoredSignal:
    row: dict


class SignalService:
    def __init__(self) -> None:
        self.rules = load_rules()
        self.watchlist_repo = WatchlistRepository()
        self.signal_repo = DailySignalRepository()
        self.provider = AkshareProvider()

    def _score_one(self, symbol: str, name: str) -> dict:
        df = add_indicators(self.provider.get_daily_bars(symbol, limit=120))
        latest = df.iloc[-1]
        prev = df.iloc[-2] if len(df) > 1 else latest

        latest_price = float(latest["close"])
        pct_change = float((latest["close"] / prev["close"] - 1) if prev["close"] else 0)
        ma10 = float(latest["ma10"]) if latest["ma10"] == latest["ma10"] else latest_price
        ma20 = float(latest["ma20"]) if latest["ma20"] == latest["ma20"] else latest_price
        ma60 = float(latest["ma60"]) if latest["ma60"] == latest["ma60"] else latest_price
        ret_5d = float(latest["ret_5d"]) if latest["ret_5d"] == latest["ret_5d"] else 0.0
        ret_20d = float(latest["ret_20d"]) if latest["ret_20d"] == latest["ret_20d"] else 0.0
        avg_turnover_20d = float(latest["avg_turnover_20d"]) if latest["avg_turnover_20d"] == latest["avg_turnover_20d"] else 0.0
        volume_ratio = 1.2

        trend = (15 if latest_price > ma20 else 0) + (15 if ma20 > ma60 else 0) + (10 if ret_20d > 0 else 0)
        strength = (10 if 0 <= pct_change <= 0.04 else 0) + (10 if 1.0 <= volume_ratio <= 2.5 else 0) + (5 if ret_5d > -0.03 else 0)
        liquidity = (10 if avg_turnover_20d >= self.rules["liquidity_rules"]["min_avg_turnover_20d"] else 0) + (10 if pct_change < 0.08 else 0)
        risk = (5 if ret_5d <= 0.15 else 0) + (5 if pct_change <= 0.04 else 0) + (5 if volume_ratio <= 3 else 0)
        total = trend + strength + liquidity + risk

        buy_ok = all(
            [
                latest_price > ma20,
                ma20 > ma60,
                total >= self.rules["score_rules"]["buy_score_threshold"],
                self.rules["signal_rules"]["min_intraday_pct_for_buy"] <= pct_change <= self.rules["signal_rules"]["max_intraday_pct_for_buy"],
                self.rules["signal_rules"]["min_volume_ratio"] <= volume_ratio <= self.rules["signal_rules"]["max_volume_ratio"],
                ret_5d <= self.rules["signal_rules"]["max_5d_return"],
            ]
        )
        sell_signal = "趋势转弱" if (latest_price < ma20 or total < self.rules["score_rules"]["weakening_score_threshold"]) else "无"
        action = "可买入" if buy_ok else ("观察" if total < self.rules["score_rules"]["hold_score_threshold"] else "继续持有")

        reasons = []
        reasons.append(f"趋势分{trend}/40")
        reasons.append(f"强弱分{strength}/25")
        reasons.append(f"流动性分{liquidity}/20")
        reasons.append(f"风险分{risk}/15")

        return {
            "trade_date": today_str(),
            "symbol": symbol,
            "name": name,
            "latest_price": latest_price,
            "ma10": ma10,
            "ma20": ma20,
            "ma60": ma60,
            "pct_change": pct_change,
            "volume_ratio": volume_ratio,
            "avg_turnover_20d": avg_turnover_20d,
            "ret_5d": ret_5d,
            "ret_20d": ret_20d,
            "trend_score": trend,
            "strength_score": strength,
            "liquidity_score": liquidity,
            "risk_score": risk,
            "total_score": total,
            "buy_signal": 1 if buy_ok else 0,
            "sell_signal": sell_signal,
            "action_label": action,
            "reason_text": "；".join(reasons),
        }

    def refresh_signals(self) -> list[dict]:
        symbols = self.watchlist_repo.list_enabled()
        rows = [self._score_one(item["symbol"], item["name"]) for item in symbols]
        self.signal_repo.bulk_upsert(rows)
        return rows

    def today_signals(self) -> list[dict]:
        return self.signal_repo.list_by_date(today_str())
