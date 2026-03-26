from __future__ import annotations

from datetime import date, datetime


def today_str() -> str:
    return date.today().isoformat()


def now_time_str() -> str:
    return datetime.now().strftime("%H:%M:%S")
