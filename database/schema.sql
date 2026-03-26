CREATE TABLE IF NOT EXISTS watchlist (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  symbol TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  sector TEXT,
  note TEXT,
  priority INTEGER DEFAULT 3,
  enabled INTEGER DEFAULT 1,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS daily_signals (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  trade_date TEXT NOT NULL,
  symbol TEXT NOT NULL,
  name TEXT NOT NULL,
  latest_price REAL,
  ma10 REAL,
  ma20 REAL,
  ma60 REAL,
  pct_change REAL,
  volume_ratio REAL,
  avg_turnover_20d REAL,
  ret_5d REAL,
  ret_20d REAL,
  trend_score INTEGER,
  strength_score INTEGER,
  liquidity_score INTEGER,
  risk_score INTEGER,
  total_score INTEGER,
  buy_signal INTEGER,
  sell_signal TEXT,
  action_label TEXT,
  reason_text TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  UNIQUE(trade_date, symbol)
);

CREATE TABLE IF NOT EXISTS trade_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  trade_date TEXT NOT NULL,
  trade_time TEXT NOT NULL,
  symbol TEXT NOT NULL,
  name TEXT NOT NULL,
  action TEXT NOT NULL,
  price REAL NOT NULL,
  quantity INTEGER NOT NULL,
  is_planned INTEGER NOT NULL,
  stop_loss_price REAL,
  take_profit_price REAL,
  buy_reason TEXT,
  sell_reason TEXT,
  note TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS discipline_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  trade_date TEXT NOT NULL,
  symbol TEXT NOT NULL,
  violation_type TEXT NOT NULL,
  severity TEXT NOT NULL,
  description TEXT NOT NULL,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
