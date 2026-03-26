# Trade Assistant Lite

本项目是一个本地运行的 Streamlit 多页面应用，用于：

- 交易纪律记录与违规识别
- 股票池盘前技术打分
- 持仓止损/止盈/趋势转弱预警

## 快速开始

```bash
pip install -r requirements.txt
streamlit run app.py
```

## 页面

- 今日总览
- 交易纪律表
- 股票池管理
- 盘前评分

## 数据库

SQLite 文件默认位于：`data/trade_assistant.db`。
首次启动会自动建表。
