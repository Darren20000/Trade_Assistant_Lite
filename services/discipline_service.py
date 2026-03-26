from __future__ import annotations

from repositories.trade_log_repository import TradeLogRepository
from repositories.discipline_log_repository import DisciplineLogRepository
from services.position_service import PositionService
from utils.time_utils import today_str


class DisciplineService:
    def __init__(self) -> None:
        self.trade_repo = TradeLogRepository()
        self.discipline_repo = DisciplineLogRepository()
        self.position_service = PositionService()

    def check_trade(self, trade: dict) -> list[dict]:
        violations: list[dict] = []
        if trade["action"] in ["买入", "加仓"] and not trade["is_planned"]:
            violations.append(self._violation(trade, "非计划内买入", "high", "录入为非计划内交易"))
        if trade["action"] in ["买入", "加仓"] and (not trade.get("stop_loss_price") or not trade.get("buy_reason")):
            violations.append(self._violation(trade, "纪律信息不完整", "medium", "买入缺少止损价或买入理由"))
        if trade["action"] in ["卖出", "减仓"] and not trade.get("sell_reason"):
            violations.append(self._violation(trade, "无理由卖出", "high", "卖出/减仓未填写原因"))

        # 单日新开仓>2
        today_trades = self.trade_repo.list_by_date(trade["trade_date"])
        new_positions = [t for t in today_trades if t["action"] == "买入"]
        if len(new_positions) > 2:
            violations.append(self._violation(trade, "过度交易", "medium", "单日新开仓次数超过2次"))

        # 亏损加仓
        if trade["action"] == "加仓":
            positions = {x["symbol"]: x for x in self.position_service.current_positions()}
            pos = positions.get(trade["symbol"])
            if pos and pos.get("pnl_ratio", 0) < 0:
                violations.append(self._violation(trade, "亏损加仓", "high", "当前持仓浮亏状态下加仓"))

        self.discipline_repo.create_many(violations)
        return violations

    def check_stop_loss_delay(self) -> list[dict]:
        rows = []
        for pos in self.position_service.current_positions():
            if pos.get("sell_signal") == "止损":
                rows.append(
                    {
                        "trade_date": today_str(),
                        "symbol": pos["symbol"],
                        "violation_type": "止损拖延",
                        "severity": "high",
                        "description": "已触发止损信号但仍持仓",
                    }
                )
        self.discipline_repo.create_many(rows)
        return rows

    @staticmethod
    def _violation(trade: dict, violation_type: str, severity: str, description: str) -> dict:
        return {
            "trade_date": trade["trade_date"],
            "symbol": trade["symbol"],
            "violation_type": violation_type,
            "severity": severity,
            "description": description,
        }
