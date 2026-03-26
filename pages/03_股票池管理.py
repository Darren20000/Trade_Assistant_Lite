import pandas as pd
import streamlit as st

from database.db import init_db
from repositories.watchlist_repository import WatchlistRepository

init_db()
repo = WatchlistRepository()

st.title("📋 股票池管理")

with st.form("watchlist_form", clear_on_submit=True):
    c1, c2, c3 = st.columns(3)
    symbol = c1.text_input("股票代码", placeholder="000001")
    name = c2.text_input("股票名称")
    sector = c3.text_input("行业", value="")
    note = st.text_input("备注", value="")
    c4, c5 = st.columns(2)
    priority = c4.number_input("优先级(1最高)", min_value=1, max_value=10, value=3)
    enabled = c5.checkbox("启用", value=True)
    submitted = st.form_submit_button("新增 / 更新")
    if submitted:
        if not symbol or not name:
            st.error("股票代码和名称必填")
        else:
            repo.upsert(symbol.strip(), name.strip(), sector.strip(), note.strip(), int(priority), 1 if enabled else 0)
            st.success(f"已保存 {symbol}")

rows = repo.list_all()
if rows:
    st.subheader("股票池列表")
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)

    del_symbol = st.selectbox("选择要删除的股票", ["-"] + [r["symbol"] for r in rows])
    if st.button("删除所选股票") and del_symbol != "-":
        repo.delete(del_symbol)
        st.warning(f"已删除 {del_symbol}")
        st.rerun()
else:
    st.info("当前无股票，请先添加。")
