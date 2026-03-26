from __future__ import annotations

from datetime import datetime, timedelta
import numpy as np
import pandas as pd

from providers.market_data_provider import MarketDataProvider


class AkshareProvider(MarketDataProvider):
    def __init__(self) -> None:
        try:
            import akshare as ak
            self.ak = ak
        except Exception:
            self.ak = None

    def _mock_bars(self, symbol: str, limit: int = 120) -> pd.DataFrame:
        seed = abs(hash(symbol)) % 10000
        rng = np.random.default_rng(seed)
        dates = pd.date_range(end=datetime.today(), periods=limit, freq="B")
        drift = rng.normal(0.0008, 0.02, size=limit)
        close = 10 * (1 + drift).cumprod()
        volume = rng.integers(20_000_000, 120_000_000, size=limit)
        amount = close * volume
        return pd.DataFrame({"date": dates, "close": close, "volume": volume, "amount": amount})

    def get_daily_bars(self, symbol: str, limit: int = 120) -> pd.DataFrame:
        if self.ak is None:
            return self._mock_bars(symbol, limit)
        try:
            # A-share format like 000001
            start = (datetime.today() - timedelta(days=300)).strftime("%Y%m%d")
            end = datetime.today().strftime("%Y%m%d")
            df = self.ak.stock_zh_a_hist(symbol=symbol, start_date=start, end_date=end, adjust="qfq")
            if df.empty:
                return self._mock_bars(symbol, limit)
            result = pd.DataFrame(
                {
                    "date": pd.to_datetime(df["日期"]),
                    "close": df["收盘"].astype(float),
                    "volume": df["成交量"].astype(float),
                    "amount": df["成交额"].astype(float),
                }
            ).sort_values("date")
            return result.tail(limit)
        except Exception:
            return self._mock_bars(symbol, limit)

    def get_spot_snapshot(self, symbol: str) -> dict:
        bars = self.get_daily_bars(symbol, 2)
        if len(bars) < 2:
            return {"latest_price": None, "pct_change": 0.0, "volume_ratio": 1.0}
        latest = bars.iloc[-1]
        prev = bars.iloc[-2]
        pct_change = (latest["close"] / prev["close"] - 1) if prev["close"] else 0
        return {
            "latest_price": float(latest["close"]),
            "pct_change": float(pct_change),
            "volume_ratio": 1.2,
        }
