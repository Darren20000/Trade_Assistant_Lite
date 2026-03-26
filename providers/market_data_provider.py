from __future__ import annotations

from abc import ABC, abstractmethod
import pandas as pd


class MarketDataProvider(ABC):
    @abstractmethod
    def get_daily_bars(self, symbol: str, limit: int = 120) -> pd.DataFrame:
        """Return daily OHLCV bars with columns: date, close, volume, amount."""

    @abstractmethod
    def get_spot_snapshot(self, symbol: str) -> dict:
        """Return current snapshot with latest_price, pct_change, volume_ratio."""
