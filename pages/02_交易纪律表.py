from datetime import date, datetime
import pandas as pd
import streamlit as st

from database.db import init_db
from repositories.trade_log_repository import TradeLogRepository
from repositories.discipline_log_repository import DisciplineLogRepository
from services.trade_service import TradeService

init_db()
trade_service = TradeService()
trade_repo = TradeLogRepository()
discipline_repo = DisciplineLogRepository()

st.title("🧭 交易纪律表")

with st.form("trade_form", clear_on_submit=True):
    c1, c2, c3 = st.columns(3)
    trade_date = c1.date_input("日期", value=date.today())
    trade_time = c2.time_input("时间", value=datetime.now().time())
    action = c3.selectbox("动作", ["买入", "卖出", "加仓", "减仓"])

    c4, c5, c6 = st.columns(3)
    symbol = c4.text_input("股票代码")
    name = c5.text_input("股票名称")
    is_planned = c6.selectbox("是否计划内", ["是", "否"])

    c7, c8, c9 = st.columns(3)
    price = c7.number_input("价格", min_value=0.0, value=0.0, format="%.3f")
    quantity = c8.number_input("数量", min_value=0, value=0, step=100)
    stop_loss = c9.number_input("止损价", min_value=0.0, value=0.0, format="%.3f")

    c10, c11 = st.columns(2)
    take_profit = c10.number_input("止盈价(可选)", min_value=0.0, value=0.0, format="%.3f")
    buy_reason = c11.text_input("买入理由(买入/加仓必填)")

    sell_reason = st.selectbox("卖出原因(卖出/减仓必填)", ["", "止损", "止盈", "趋势转弱", "调仓", "其他"])
    note = st.text_input("备注")

    submitted = st.form_submit_button("保存交易")

if submitted:
    if not symbol or not name or price <= 0 or quantity <= 0:
        st.error("股票代码、名称、价格、数量为必填且必须有效")
    elif action in ["买入", "加仓"] and (stop_loss <= 0 or not buy_reason):
        st.error("买入/加仓必须填写止损价和买入理由")
    elif action in ["卖出", "减仓"] and not sell_reason:
        st.error("卖出/减仓必须填写卖出原因")
    else:
        trade = {
            "trade_date": trade_date.isoformat(),
            "trade_time": trade_time.strftime("%H:%M:%S"),
            "symbol": symbol.strip(),
            "name": name.strip(),
            "action": action,
            "price": float(price),
            "quantity": int(quantity),
            "is_planned": 1 if is_planned == "是" else 0,
            "stop_loss_price": float(stop_loss) if stop_loss > 0 else None,
            "take_profit_price": float(take_profit) if take_profit > 0 else None,
            "buy_reason": buy_reason.strip() if buy_reason else None,
            "sell_reason": sell_reason if sell_reason else None,
            "note": note,
        }
        violations = trade_service.record_trade(trade)
        st.success("交易已保存")
        if violations:
            st.warning(f"检测到 {len(violations)} 条违规，请复盘。")

st.subheader("当日交易记录")
today = date.today().isoformat()
today_df = pd.DataFrame(trade_repo.list_by_date(today))
st.dataframe(today_df, use_container_width=True, hide_index=True)

st.subheader("当日违规记录")
vio_df = pd.DataFrame(discipline_repo.list_by_date(today))
st.dataframe(vio_df, use_container_width=True, hide_index=True)
