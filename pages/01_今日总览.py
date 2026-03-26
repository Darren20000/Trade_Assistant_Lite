from datetime import date
import pandas as pd
import streamlit as st

from database.db import init_db
from repositories.daily_signal_repository import DailySignalRepository
from repositories.discipline_log_repository import DisciplineLogRepository
from services.position_service import PositionService
from services.signal_service import SignalService
from services.discipline_service import DisciplineService

init_db()
signal_service = SignalService()
position_service = PositionService()
discipline_service = DisciplineService()
signal_repo = DailySignalRepository()
discipline_repo = DisciplineLogRepository()

today = date.today().isoformat()

st.title("🏠 今日总览")

# 每次打开总览补一次止损拖延检查
_ = discipline_service.check_stop_loss_delay()

signals = signal_repo.list_by_date(today)
positions = position_service.current_positions()
violations = discipline_repo.list_by_date(today)

buy_candidates = [s for s in signals if s["buy_signal"] == 1]
sell_warnings = [p for p in positions if p["sell_signal"] != "无"]
best_stock = signals[0]["name"] if signals else "-"

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("当前持仓数量", len(positions))
c2.metric("今日买入候选", len(buy_candidates))
c3.metric("今日卖出预警", len(sell_warnings))
c4.metric("今日最高分股票", best_stock)
c5.metric("今日纪律违规", len(violations))

st.subheader("持仓预警区")
pos_df = pd.DataFrame(positions)
if not pos_df.empty:
    only_sell = st.checkbox("只看卖出预警")
    if only_sell:
        pos_df = pos_df[pos_df["sell_signal"] != "无"]
    st.dataframe(pos_df, use_container_width=True, hide_index=True)
else:
    st.info("暂无持仓")

st.subheader("股票池晨检区")
sig_df = pd.DataFrame(signals)
if not sig_df.empty:
    col1, col2 = st.columns(2)
    with col1:
        only_buy = st.checkbox("只看买入候选")
    with col2:
        sort_desc = st.checkbox("按总分排序", value=True)
    if only_buy:
        sig_df = sig_df[sig_df["buy_signal"] == 1]
    if sort_desc:
        sig_df = sig_df.sort_values("total_score", ascending=False)
    st.dataframe(sig_df, use_container_width=True, hide_index=True)

    pick = st.selectbox("查看股票评分拆解", ["-"] + sig_df["symbol"].tolist())
    if pick != "-":
        detail = sig_df[sig_df["symbol"] == pick].iloc[0]
        st.write(
            {
                "趋势分": detail["trend_score"],
                "强弱分": detail["strength_score"],
                "流动性分": detail["liquidity_score"],
                "风险分": detail["risk_score"],
                "原因说明": detail["reason_text"],
            }
        )
else:
    st.info("今日暂无晨检数据，请到“盘前评分”页面刷新。")
