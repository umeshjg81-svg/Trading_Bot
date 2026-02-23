# 🦁 LION_MONK Trading Bot

**Patient as a Monk. Aggressive as a Lion.**

A sophisticated algorithmic trading bot for the Indian stock market (NSE) using multi-strategy signal fusion, event-aware risk management, and strict capital preservation rules.

---

## 📋 Table of Contents

- [Features](#features)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Architecture](#architecture)
- [Strategies](#strategies)
- [Risk Management](#risk-management)
- [Usage](#usage)
- [Logging & Monitoring](#logging--monitoring)
- [Security](#security)
- [Troubleshooting](#troubleshooting)

---

## ✨ Features

✅ **Multi-Strategy Fusion**
- SMC (Smart Money Concepts) - Order Blocks & Fair Value Gaps
- ORB (Open Range Breakout) - First-hour volatility trades
- S/R Engine - Support/Resistance bounce detection

✅ **Event-Aware Trading**
- Automatic market regime detection (BULLISH, NEUTRAL, BEARISH, WATCH)
- US Economic calendar (CPI, NFP, Powell speeches)
- India calendar (RBI MPC, Budget, FY-end)
- Grade restrictions based on event impact

✅ **Grade-Based Risk Management**
- **A+**: 10% capital per trade (bullish regime + confluence)
- **A**: 5% capital (confirmed signals)
- **B**: 2% capital (weak signals)
- **C**: 0% (blocked - blackout periods, weak confluences)

✅ **Capital Protection**
- Daily loss limit: 8% of capital (then stop)
- Max 3 simultaneous open trades
- Mandatory stop-loss on every trade
- Trailing stops to protect profits
- Paper trading mode for backtesting

✅ **Live Monitoring**
- Real-time Telegram alerts for all trades
- P&L tracking, status updates
- Live price feed via Shoonya WebSocket

---

## 🚀 Quick Start

### 1. **Clone & Setup Virtual Environment**

```bash
# Clone the repo
git clone <repo-url>
cd LION_MONK

# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate
```

### 2. **Install Dependencies**

```bash
pip install -r requirements.txt
```

### 3. **Configure Credentials**

```bash
# Copy template
cp .env.example .env

# Edit .env with your credentials
# vi .env  or  code .env
```

**Required credentials:**
- Shoonya broker account (USER_ID, PASSWORD, API_KEY, TOTP_SECRET)
- Telegram bot token & chat ID (for alerts)

### 4. **Run the Bot**

```bash
python main.py
```

**Output:**
```
╔══════════════════════════════════╗
║      LION_MONK TRADING BOT       ║
║   Patient. Precise. Powerful.    ║
║   Hard earned money protected.   ║
╚══════════════════════════════════╝

  Mode: 📝 PAPER TRADING

✅ LION_MONK: Login successful!
📡 Subscribed to Nifty live feed
🌅 Market regime is BULLISH
⏳ Market opens 09:15 IST | Now: 08:45:23
✅ Market is open — starting!

🦁 LION_MONK is running...
   Press Ctrl+C to stop

  💹 Nifty: 23456.50 | P&L: ₹0 | Trades: 0 | Open: 0
```

---

## ⚙️ Configuration

### Environment Variables (`.env`)

```bash
# Shoonya API Credentials (REQUIRED)
SHOONYA_USER_ID="YOUR_USER_ID"
SHOONYA_PASSWORD="YOUR_PASSWORD"
SHOONYA_VENDOR_CODE="YOUR_VENDOR_CODE"
SHOONYA_API_KEY="YOUR_API_KEY"
SHOONYA_TOTP_SECRET="YOUR_TOTP_SECRET"
SHOONYA_IMEI="abc1234"

# Telegram (REQUIRED for alerts)
TELEGRAM_BOT_TOKEN="YOUR_BOT_TOKEN"
TELEGRAM_CHAT_ID="YOUR_CHAT_ID"

# Capital Settings (defaults shown)
CAPITAL=10000                 # Trading capital in ₹
MAX_OPEN_TRADES=3            # Max simultaneous positions
DAILY_LOSS_LIMIT_PCT=0.08    # Daily loss limit: 8% = stop

# Risk Per Grade (as % of capital)
GRADE_A_PLUS_RISK=0.10       # A+ = 10% risk
GRADE_A_RISK=0.05            # A = 5% risk
GRADE_B_RISK=0.02            # B = 2% risk
GRADE_C_RISK=0.00            # C = skip (0% risk)

# Trading Instruments
NIFTY_TOKEN="26000"          # Shoonya token for Nifty 50
EXCHANGE="NSE"

# Mode
PAPER_TRADING=True           # Set to False for LIVE trading ⚠️

# Logging
LOG_LEVEL="INFO"             # DEBUG, INFO, WARNING, ERROR
```

---

## 🏗️ Architecture

### System Overview

```
┌─────────────────────────────────────────────┐
│          main.py (Entry Point)              │
│  - Handles market hours                     │
│  - Manages event loop & websocket           │
│  - Orchestrates startup/shutdown            │
└─────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────┐
│     core/broker.py (Shoonya API)            │
│  - Login & authentication                   │
│  - Historical data fetching                 │
│  - Order placement (live/paper)             │
│  - WebSocket feed subscription              │
└─────────────────────────────────────────────┘
          ↓                          ↓
┌──────────────────┐      ┌──────────────────┐
│ core/data_feed   │      │ core/telegram    │
│  - Live ticks    │      │  - Alerts        │
│  - Price updates │      │  - Status        │
└──────────────────┘      └──────────────────┘
                    ↓
┌─────────────────────────────────────────────┐
│  master/controller.py (Master Brain)        │
│  - Morning setup (regime, events)           │
│  - Tick processing (signal generation)      │
│  - End-of-day close (cleanup)               │
└─────────────────────────────────────────────┘
     ↓              ↓              ↓
┌──────────┐  ┌──────────┐  ┌──────────┐
│ SMCSlave │  │ ORBSlave │  │ SREngine │
│ (Blocks/ │  │ (Range   │  │ (Support/│
│  FVGs)   │  │ Breakout)│  │ Resist)  │
└──────────┘  └──────────┘  └──────────┘
     ↓              ↓              ↓
   Signals ─────────┴────────────┬─ Signals
                                 ↓
                    ┌─────────────────────┐
                    │ SignalGrader        │
                    │ - Grade (A+/A/B/C)  │
                    │ - Size calculation  │
                    │ - Event filtering   │
                    └─────────────────────┘
                                 ↓
                    ┌─────────────────────┐
                    │ RiskManager         │
                    │ - Can we trade?     │
                    │ - P&L tracking      │
                    │ - Position sizing   │
                    │ - Daily limits      │
                    └─────────────────────┘
                                 ↓
                    ┌─────────────────────┐
                    │ OrderManager        │
                    │ - Place orders      │
                    │ - Manage SL/Target  │
                    │ - Paper trading     │
                    └─────────────────────┘
```

### Key Components

| Module | Purpose |
|--------|---------|
| **main.py** | Entry point, market hours, event loop |
| **core/broker.py** | Shoonya API integration, auth, orders |
| **core/data_feed.py** | WebSocket subscription, live ticks |
| **core/telegram.py** | Alert messaging |
| **core/order_manager.py** | Order lifecycle, SL/TP management |
| **master/controller.py** | Central orchestrator, signal routing |
| **slaves/smc_slave.py** | SMC strategy (blocks, FVGs) |
| **slaves/orb_slave.py** | ORB strategy (range breakout) |
| **strategy/sr_engine.py** | Support/Resistance detection |
| **strategy/signal.py** | Signal dataclass, grader logic |
| **strategy/market_regime.py** | Event calendar, regime detection |
| **risk/manager.py** | Capital protection, position sizing |

---

## 📈 Strategies

### 1. **SMC (Smart Money Concepts)**

**Logic:** Identifies institutional order accumulation/distribution zones

- **Order Blocks**: Recent price levels where institutions accumulated orders
- **Fair Value Gaps (FVGs)**: Imbalances left after quick moves
- **Signal**: Price retraces to block → volume confirms → trade

**Grade Boost:**
- Confluence with S/R: +1 grade
- Volume spikes: +1 grade
- Bullish/neutral regime: Base A/B

**Files:** `slaves/smc_slave.py`

---

### 2. **ORB (Open Range Breakout)**

**Logic:** Trades the first hour volatility around Nifty open (9:15–10:15 IST)

- **Setup**: High/Low of first 15min candles
- **Breakout**: Price breaks above high or below low
- **Signal**: Momentum ride on high volume

**Parameters:**
- Time window: 9:15–10:15 IST
- Min volume increase: +30% vs 30-day avg
- Risk/Reward: typically 1:2

**Files:** `slaves/orb_slave.py`

---

### 3. **S/R Engine**

**Logic:** Identifies support/resistance from recent price structure

- **Support**: Multiple price bounces from same level = strength
- **Resistance**: Similar pattern above current price
- **Signal**: Price approaches level → entry, S/R = stop/target

**Clustering:** Levels within 0.3% grouped together

**Files:** `strategy/sr_engine.py`

---

## 🛡️ Risk Management

### Grade System

**Signal grades based on:**
1. **Confluence** (how many strategies agree?)
   - 1 signal = B
   - 2+ signals = A
   - 3+ signals + trend = A+

2. **Volume Confirmation**
   - Volume spike 30%+ above avg = OK
   - Low volume = risk reduction

3. **Market Regime**
   - BULLISH → long trades A+
   - NEUTRAL → long A, short B
   - WATCH → only A+
   - BLACKOUT → no trades

4. **Event Impact**
   - HIGH: only A+
   - CAUTION: A+ / A
   - WATCH: A+ / A / B
   - CLEAR: all grades

**Position Size Calculation:**

```python
# Example: A+ grade signal
risk_pct = CAPITAL * GRADE_A_PLUS_RISK  # 10% = ₹1000
stop_loss_points = entry - stop         # e.g., 50 points
qty = risk_pct / stop_loss_points       # = 20 shares
```

### Daily Loss Limit

```
Daily P&L = Sum of all closed trades today
If Daily P&L < -₹800 (8% of ₹10k):
  → System stops accepting new signals
  → Must wait until next day
```

### Position Constraints

- **Max 3 open trades** simultaneously
- **Mandatory stop-loss** on every trade
- **Trailing stops** after 2R profit
- **Protected stops** in strong trend (1.5R minimum)

---

## 💻 Usage

### Run in Paper Trading Mode

```bash
# Default: PAPER_TRADING=True
python main.py

# All trades simulated, no real money at risk
# Compare paper P&L vs live to validate system
```

### Run in Live Trading Mode

⚠️ **WARNING: Real money at risk**

```bash
# Edit .env
PAPER_TRADING=False

# Run with EXTREME caution!
python main.py
```

### Monitoring

**Console Output:**
```
💹 Nifty: 23456.50 | P&L: ₹+450 | Trades: 2 | Open: 1
```

**Telegram Alerts:** (every signal, fill, close, daily summary)

```
🦁 LION_MONK SIGNAL
━━━━━━━━━━━━━━━━━━
🟢 BUY NIFTY

💰 Entry: 23450.00
🎯 Target: 23500.00
🛑 Stop: 23400.00

📊 R:R: 1 : 2.0
🔖 Reason: SMC OB + S/R + ORB confluence
🕐 23 Feb 2026  10:45:32 IST
```

**Log Files:**
- `logs/errors.log` - All errors
- `logs/signals.log` - Signal generation
- `logs/trades.log` - Order fills & closes

---

## 📊 Logging & Monitoring

### Log Levels

| Level | Use Case |
|-------|----------|
| **DEBUG** | Signal internals, detailed calculations |
| **INFO** | Trade entries, exits, regime changes |
| **WARNING** | Skipped signals, connection issues |
| **ERROR** | API failures, order rejections |

### Viewing Logs

```bash
# Real-time errors
tail -f logs/errors.log

# All signals today
grep "SIGNAL" logs/signals.log

# Trades from last hour
grep "TARGET_HIT\|SL_HIT" logs/trades.log
```

### Daily Telegram Summary (EOD)

```
📊 *DAILY SUMMARY*
━━━━━━━━━━━━━━━━━━
📅 23 Feb 2026

✅ Trades Won: 3
❌ Trades Lost: 1
Days Win Rate: 75%

💰 Gross P&L: ₹+1,200
📊 Net P&L: ₹+950 (after commissions)
📈 Capital: ₹10,950 (+9.5%)

🔄 Open Positions: 0
⏰ Max Drawdown: -₹340
🔖 Best Trade: +₹600
```

---

## 🔐 Security

### ⚠️ CRITICAL: Never Commit Credentials

**DO:**
✅ Copy `.env.example` → `.env`
✅ Fill in your credentials in `.env`
✅ Git tracks `.env.example` only
✅ Keep `.env` local & private
✅ Use strong API keys (rotate regularly)

**DON'T:**
❌ Paste credentials into code
❌ Commit `.env` file
❌ Share API keys in messages
❌ Hardcode passwords (anywhere!)

### Environment Variable Precedence

```python
# config.py loads in order:
1. .env file (if exists)
2. System environment variables
3. Defaults (for optional params)
4. Raises error (for required params)
```

### Best Practices

```bash
# Rotate API keys monthly
# Keep IMEI secret (broker-specific)
# Use app-specific Telegram bot token
# Enable 2FA on broker account
# Monitor login attempts in broker dashboard
```

---

## ❓ Troubleshooting

### Bot Won't Login

```
❌ Login error: Invalid credentials
```

**Fix:**
- Check `.env` file is created
- Verify SHOONYA_USER_ID, SHOONYA_PASSWORD, SHOONYA_API_KEY
- Ensure TOTP is current (changes every 30 seconds)
- Test broker credentials on web portal first

---

### No Live Price Feed

```
⏳ Waiting for price feed...
```

**Fix:**
- Check internet connection
- Verify broker server status
- Restart bot: `Ctrl+C` + `python main.py`
- Check firewall (may block WebSocket)

---

### Trades Not Placed in Live Mode

```
⚠️  Order rejected: Insufficient capital
```

**Fix:**
- Check available capital in broker (collateral, margins)
- Verify EXCHANGE and NIFTY_TOKEN match broker
- Confirm account is funded
- Check market hours (9:15–15:25 IST only)

---

### Event Calendar Errors

```
❌ Unable to fetch Fed/RBI calendar
   Using hardcoded dates...
```

**Status:** System falls back to hardcoded 2026 event dates. Manually update `strategy/market_regime.py` in January 2027.

**Workaround:** Edit FOMC_2026, RBI_MPC_2026, US_CPI_2026 directly in source before running.

---

### High Memory Usage

**Common causes:**
- Historical data too large (> 5 years?)
- Log files growing (rotate weekly)
- Many unclosed debug prints

**Fix:**
```bash
# Clear old logs
rm logs/*.log

# Reduce HISTORICAL_DAYS in main.py
HISTORICAL_DAYS = 30  # default, safe
```

---

### Telegram Not Sending

```
❌ Telegram error: Invalid token
```

**Fix:**
- Verify TELEGRAM_BOT_TOKEN format: `1234567:ABCxyz...`
- Ensure bot is in chat (send `/start` to bot)
- Confirm TELEGRAM_CHAT_ID is numeric
- Test via: `curl -X POST https://api.telegram.org/bot<TOKEN>/sendMessage -d chat_id=<ID> -d text=test`

---

## 📞 Support & Contribution

**Issues?**
- Check this README first
- Review logs in `logs/` folder
- Enable DEBUG logging: `LOG_LEVEL=DEBUG`

**Contributing?**
- Fork the repo
- Create feature branch: `git checkout -b feature/xyz`
- Test thoroughly in PAPER mode
- Submit PR with clear descriptions

---

## ⚖️ Disclaimer

🚨 **This bot trades real money. Use at your own risk.**

- Past performance ≠ future results
- Market conditions change; strategy may underperform
- Technical failures possible (API, network, etc.)
- Always use stop-losses
- Start with small capital
- Test in PAPER mode first
- Never risk capital you can't afford to lose

**Use this tool responsibly. Respect the market. 🙏**

---

## 📜 License

MIT License — See LICENSE file

---

## 🦁 Philosophy

> *Trading is 10% skill, 20% luck, 70% discipline.*
> 
> *We focus on the 70%:*
> - *Strict risk rules (no exceptions)*
> - *Mechanical signal generation (no emotions)*
> - *Daily loss limits (capital preservation)*
> - *Consistent review (continuous improvement)*
>
> *Patient as a monk. Aggressive as a lion.*

---

**LION_MONK Trading Bot** © 2026
