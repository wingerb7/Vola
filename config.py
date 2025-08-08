import os
from dotenv import load_dotenv

load_dotenv()

# ETFs to track (uitgebreid met SPY, QQQ)
TRACKED_ETFS = ["TQQQ", "SOXL", "TECL", "FNGU", "ARKK", "SPY", "QQQ"]

# Risk thresholds
THRESHOLDS = {
    "volatility": 0.04,  # 4% daily volatility
    "sharpe": 1.0,       # Minimum Sharpe ratio
    "var_limit": -0.05,  # 5% Value at Risk limit
    "max_drawdown": 0.15, # 15% maximum drawdown
    "beta_limit": 2.0    # Maximum beta
}

# Slack configuration
SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
SLACK_CHANNEL_ID = os.getenv("SLACK_CHANNEL_ID")
SLACK_WARNING_CHANNEL_ID = os.getenv("SLACK_WARNING_CHANNEL_ID", SLACK_CHANNEL_ID)

# Monitoring settings
CHECK_INTERVAL_MINUTES = int(os.getenv("CHECK_INTERVAL_MINUTES", 60))
DAILY_REPORT_TIME = os.getenv("DAILY_REPORT_TIME", "09:00")
WEEKLY_REPORT_DAY = os.getenv("WEEKLY_REPORT_DAY", "monday")

# Trading hours (UTC)
MARKET_OPEN_HOUR = int(os.getenv("MARKET_OPEN_HOUR", 14))
MARKET_CLOSE_HOUR = int(os.getenv("MARKET_CLOSE_HOUR", 21))

# Risk calculation parameters
LOOKBACK_DAYS = 30
CONFIDENCE_LEVEL = 0.95

# Data storage settings
DATA_DIR = os.getenv("DATA_DIR", "data")
DAYS_TO_KEEP_DATA = int(os.getenv("DAYS_TO_KEEP_DATA", 30))

# Logging settings
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "volatility_bot.log")

# Strategy settings
ENABLE_STRATEGY_ADVICE = os.getenv("ENABLE_STRATEGY_ADVICE", "true").lower() == "true"
STRATEGY_UPDATE_INTERVAL = int(os.getenv("STRATEGY_UPDATE_INTERVAL", 15))  # minutes
