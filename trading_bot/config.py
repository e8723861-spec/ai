"""
Trading Bot Configuration
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
BINANCE_API_KEY = os.getenv('BINANCE_API_KEY')
BINANCE_API_SECRET = os.getenv('BINANCE_API_SECRET')
TESTNET = False  # Set to True for testing without real money

# Trading Configuration
INITIAL_BALANCE = float(os.getenv('INITIAL_BALANCE', 27))
MAX_POSITION_SIZE = float(os.getenv('MAX_POSITION_SIZE', 0.95))
STOP_LOSS_PERCENT = float(os.getenv('STOP_LOSS_PERCENT', 3))
TAKE_PROFIT_PERCENT = float(os.getenv('TAKE_PROFIT_PERCENT', 8))

# Technical Indicators
RSI_PERIOD = int(os.getenv('RSI_PERIOD', 14))
RSI_OVERSOLD = int(os.getenv('RSI_OVERSOLD', 30))
RSI_OVERBOUGHT = int(os.getenv('RSI_OVERBOUGHT', 70))

# Risk Management
MAX_OPEN_POSITIONS = int(os.getenv('MAX_OPEN_POSITIONS', 3))
COOLDOWN_MINUTES = int(os.getenv('COOLDOWN_MINUTES', 5))
TREND_FILTER_ENABLED = os.getenv('TREND_FILTER_ENABLED', 'True') == 'True'
USE_STOP_LOSS = os.getenv('USE_STOP_LOSS', 'True') == 'True'

# Trading Pairs (Top 10 Altcoins)
TRADING_PAIRS = os.getenv('TRADING_PAIRS', 'ETHUSDT,ADAUSDT,DOGEUSDT,XRPUSDT,LINKUSDT,LTCUSDT,MATICUSDT,AVAXUSDT,SOLUSDT,UNIUSDT').split(',')

# Fee Configuration (Binance Maker/Taker fees)
BINANCE_MAKER_FEE = 0.001  # 0.1%
BINANCE_TAKER_FEE = 0.001  # 0.1%
SLIPPAGE_PERCENT = 0.5  # Expected slippage

# Timeframes for analysis
FAST_TIMEFRAME = '5m'  # For quick entry signals
SLOW_TIMEFRAME = '1h'  # For trend confirmation
LOGGING_LEVEL = 'INFO'
