import pandas as pd
import streamlit as st

from database.db import init_db
from services.signal_service import SignalService

init_db()
service = SignalService()

st.title("⚙️ 盘前评分")

if st.button("一键刷新评分", type="primary"):
    rows = service.refresh_signals()
    st.success(f"刷新完成：{len(rows)} 只股票")

signals = service.today_signals()
if not signals:
    st.info("今日暂无评分数据，请先点击“一键刷新评分”。")
else:
    df = pd.DataFrame(signals)
    options = ["全部", "可买入", "继续持有", "观察", "卖出"]
    selected = st.selectbox("筛选建议", options)
    if selected != "全部":
        df = df[df["action_label"] == selected]
    df = df.sort_values("total_score", ascending=False)
    st.dataframe(df, use_container_width=True, hide_index=True)
