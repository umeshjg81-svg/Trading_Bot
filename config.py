# ─────────────────────────────────────────
# LION_MONK Trading Bot
# config.py — All settings from environment
# Patient as a monk. Aggressive as a lion.
# ─────────────────────────────────────────

import os
from dotenv import load_dotenv

# Load .env file if it exists
load_dotenv()

def _get_env(key: str, default=None):
    """Safely get environment variable with optional default."""
    val = os.getenv(key, default)
    if val is None:
        raise ValueError(f"Missing required environment variable: {key}")
    return val

def _get_env_int(key: str, default=None):
    """Get environment variable as integer."""
    val = os.getenv(key, default)
    if val is None:
        raise ValueError(f"Missing required environment variable: {key}")
    return int(val)

def _get_env_float(key: str, default=None):
    """Get environment variable as float."""
    val = os.getenv(key, default)
    if val is None:
        raise ValueError(f"Missing required environment variable: {key}")
    return float(val)

def _get_env_bool(key: str, default=None):
    """Get environment variable as boolean."""
    val = os.getenv(key, default)
    if val is None:
        raise ValueError(f"Missing required environment variable: {key}")
    return val.lower() in ('true', '1', 'yes', 'on')


class Config:
    # ── Shoonya Credentials ──
    USER_ID      = _get_env('SHOONYA_USER_ID')
    PASSWORD     = _get_env('SHOONYA_PASSWORD')
    VENDOR_CODE  = _get_env('SHOONYA_VENDOR_CODE')
    API_KEY      = _get_env('SHOONYA_API_KEY')
    TOTP_SECRET  = _get_env('SHOONYA_TOTP_SECRET')
    IMEI         = _get_env('SHOONYA_IMEI', 'abc1234')

    # ── Telegram ──
    TELEGRAM_BOT_TOKEN = _get_env('TELEGRAM_BOT_TOKEN')
    TELEGRAM_CHAT_ID   = _get_env_int('TELEGRAM_CHAT_ID')

    # ── Capital Settings ──
    CAPITAL            = _get_env_float('CAPITAL', '10000')
    MAX_OPEN_TRADES    = _get_env_int('MAX_OPEN_TRADES', '3')
    DAILY_LOSS_LIMIT   = _get_env_float('DAILY_LOSS_LIMIT_PCT', '0.08')

    # ── Risk Per Grade ──
    GRADE_A_PLUS_RISK  = _get_env_float('GRADE_A_PLUS_RISK', '0.10')
    GRADE_A_RISK       = _get_env_float('GRADE_A_RISK', '0.05')
    GRADE_B_RISK       = _get_env_float('GRADE_B_RISK', '0.02')
    GRADE_C_RISK       = _get_env_float('GRADE_C_RISK', '0.00')

    # ── Instruments ──
    NIFTY_TOKEN  = _get_env('NIFTY_TOKEN', '26000')
    EXCHANGE     = _get_env('EXCHANGE', 'NSE')

    # ── STOCK TRADING (NEW) ──
    ENABLE_STOCK_TRADING = _get_env_bool('ENABLE_STOCK_TRADING', 'True')
    STOCK_CAPITAL = _get_env_float('STOCK_CAPITAL', '10000')
    MAX_STOCK_POSITIONS = _get_env_int('MAX_STOCK_POSITIONS', '3')
    DAILY_STOCK_LOSS_LIMIT_PCT = _get_env_float('DAILY_STOCK_LOSS_LIMIT_PCT', '0.02')  # -2%
    
    # Position sizing by signal grade
    STOCK_POSITION_SIZE_A_PLUS = _get_env_float('STOCK_POSITION_SIZE_A_PLUS', '5000')
    STOCK_POSITION_SIZE_A = _get_env_float('STOCK_POSITION_SIZE_A', '3500')
    STOCK_POSITION_SIZE_B = _get_env_float('STOCK_POSITION_SIZE_B', '2000')
    STOCK_POSITION_SIZE_C = _get_env_float('STOCK_POSITION_SIZE_C', '0')
    
    # Volume & liquidity filters
    MIN_STOCK_VOLUME = _get_env_int('MIN_STOCK_VOLUME', '100000')  # 1 lakh shares minimum
    MAX_SPREAD_PCT = _get_env_float('MAX_SPREAD_PCT', '0.5')  # Bid-ask spread < 0.5%
    
    # Sector screening
    SECTOR_BULLISH_THRESHOLD = _get_env_float('SECTOR_BULLISH_THRESHOLD', '0.5')  # % change
    ENABLE_SECTOR_FILTERING = _get_env_bool('ENABLE_SECTOR_FILTERING', 'True')
    
    # Market hours for stock trading (same as NIFTY)
    MARKET_OPEN = "09:15"
    MARKET_CLOSE = "15:30"
    AUTO_EXIT_TIME = "15:25"  # Exit all positions 5 min before close

    # ── Cash / Product enforcement ──
    # When True, force all orders to use cash-equity product (CNC) and block derivatives
    FORCE_CASH_ONLY = _get_env_bool('FORCE_CASH_ONLY', 'True')
    # Broker product code to use for cash equity orders (Shoonya commonly uses 'C' or 'CNC' in wrappers)
    STOCK_PRODUCT_TYPE = _get_env('STOCK_PRODUCT_TYPE', 'C')
    # If True, attempt to read broker funds via API.get_limits() before placing orders
    CHECK_BROKER_FUNDS = _get_env_bool('CHECK_BROKER_FUNDS', 'True')
    # Keep a safety buffer of available funds (pct) when sizing orders
    BROKER_FUNDS_BUFFER_PCT = _get_env_float('BROKER_FUNDS_BUFFER_PCT', '0.1')  # 10% buffer
    
    # ── Mode ──
    PAPER_TRADING = _get_env_bool('PAPER_TRADING', 'True')

    # ── Logging ──
    LOG_LEVEL = _get_env('LOG_LEVEL', 'INFO')