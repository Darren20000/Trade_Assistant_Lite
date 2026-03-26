import streamlit as st

from database.db import init_db

st.set_page_config(page_title="Trade Assistant Lite", page_icon="📈", layout="wide")
init_db()

st.title("📈 Trade Assistant Lite")
st.markdown("一个帮你 **守纪律 + 看股票池** 的本地交易执行助手。")
st.info("请从左侧页面进入：今日总览 / 交易纪律表 / 股票池管理 / 盘前评分")
