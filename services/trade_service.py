from __future__ import annotations

from repositories.trade_log_repository import TradeLogRepository
from services.discipline_service import DisciplineService


class TradeService:
    def __init__(self) -> None:
        self.trade_repo = TradeLogRepository()
        self.discipline_service = DisciplineService()

    def record_trade(self, trade: dict) -> list[dict]:
        self.trade_repo.create(trade)
        return self.discipline_service.check_trade(trade)
