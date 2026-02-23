# 🏗️ LION_MONK Architecture: Code Component Mapping

## Visual: WHERE EACH DECISION IS MADE

```
┌──────────────────────────────────────────────────────────────────┐
│                    TICK / NEW PRICE DATA                         │
│                    (Every 5 minutes)                             │
└──────────────────────────────────┬───────────────────────────────┘
                                   │
                    ┌──────────────┴──────────────┐
                    │                             │
                    ▼                             ▼
        ┌──────────────────────┐    ┌──────────────────────┐
        │   IS IT 09:15 AM?    │    │   IS IT 15:25 PM?    │
        │   (Market Open)      │    │   (Close all trades) │
        │   main.py:120        │    │   main.py:580        │
        └──────────────────────┘    └──────────────────────┘


                                   │
                    ┌──────────────┴──────────────┐
                    │                             │
                    ▼                             ▼
        ┌──────────────────────┐    ┌──────────────────────┐
        │   MORNING_SETUP()    │    │   END_OF_DAY()       │
        │ master/controller.py │    │ master/controller.py │
        │ - Check regime       │    │ - Close positions    │
        │ - Load data          │    │ - Report P&L         │
        │ - Initialize slaves  │    │                      │
        └──────────────────────┘    └──────────────────────┘


                    ▼
        ┌──────────────────────────────────────────┐
        │  🏦 INSTITUTIONAL ENTRY CHECK             │
        │  (IS SMART MONEY ENTERING HERE?)         │
        │  File: slaves/smc_slave.py               │
        ├──────────────────────────────────────────┤
        │  Method 1: CHECK ORDER BLOCKS (OB)       │
        │  ───────────────────────────────────────│
        │  Code: _find_order_blocks()              │
        │  Logic:                                  │
        │    - Last bearish candle BEFORE upMove   │
        │    - Current price = return to OB zone   │ 
        │    - Volume confirmation needed          │
        │    - SIGNAL: BUY when price @ OB zone    │
        │                                          │
        │  Method 2: CHECK FAIR VALUE GAPS (FVG)  │
        │  ───────────────────────────────────────│
        │  Code: _find_fvgs()                      │
        │  Logic:                                  │
        │    - 3-candle imbalance pattern          │
        │    - Gap left unfilled after fast move   │
        │    - Market will return to fill gap      │
        │    - SIGNAL: BUY when price fills gap    │
        │                                          │
        │  Output: List of signals                 │
        │  [{                                      │
        │    "side": "BUY",                        │
        │    "entry": 23450.5,                     │
        │    "target": 23500,                      │
        │    "stop": 23400,                        │
        │    "source": "SMC",                      │
        │    "reason": "Bullish OB"                │
        │  }]                                      │
        └──────────────────────────────────────────┘
                    ▼
        ┌──────────────────────────────────────────┐
        │  📊 MARKET REGIME CHECK                   │
        │  (IS IT SAFE TO TRADE TODAY?)            │
        │  File: strategy/market_regime.py          │
        ├──────────────────────────────────────────┤
        │  Check 1: INDIA EVENTS                   │
        │  ───────────────────────────────────────│
        │  - RBI MPC decision?       → BLACKOUT   │
        │  - Budget announcement?    → BLACKOUT   │
        │  - F&O expiry this week?   → WATCH     │
        │  - Result season active?   → CAUTION   │
        │                                          │
        │  Check 2: US MACRO EVENTS                │
        │  ───────────────────────────────────────│
        │  - CPI release TODAY?      → WATCH     │
        │  - NFP release TODAY?      → WATCH     │
        │  - Powell speech TODAY?    → CAUTION   │
        │  - Gap risk (T+1)?         → SCALE 50% │
        │                                          │
        │  Output: REGIME + POSITION SCALE        │
        │  {                                       │
        │    "regime": "CAUTION",                  │
        │    "position_scale": 0.65,               │
        │    "events": ["RBI Decision tomorrow"],  │
        │  }                                       │
        │                                          │
        │  REGIME RULES:                           │
        │  ─────────────────────────────────────  │
        │  BLACKOUT   → ❌ NO TRADES AT ALL        │
        │  CAUTION    → ⚠️ ONLY A+ SIGNALS         │
        │  WATCH      → 👀 NO B SIGNALS            │
        │  CLEAR      → ✅ ALL SIGNALS OK          │
        └──────────────────────────────────────────┘
                    ▼
        ┌──────────────────────────────────────────┐
        │  ⭐ SIGNAL GRADING                        │
        │  (HOW GOOD IS THIS SIGNAL?)              │
        │  File: strategy/signal.py                 │
        ├──────────────────────────────────────────┤
        │  Grade based on CONFLUENCE                │
        │  (How many signals agree?)                │
        │                                          │
        │  Input: All signals from all sources     │
        │  - SMC: Bullish OB detected              │
        │  - ORB: Breakout confirmed               │
        │  - S/R: Bounce from support              │
        │  - Breakout: Pattern completed           │
        │                                          │
        │  Confluence Scoring:                     │
        │  ─────────────────────────────────────  │
        │  4+ signals agree → A+ (10% risk)        │
        │  3 signals agree  → A  (5% risk)         │
        │  2 signals agree  → B  (2% risk)         │
        │  1 signal alone   → C  (skip)            │
        │                                          │
        │  Then DOWNGRADE if regime restricts:    │
        │  - BLACKOUT → ❌ All become C (skip)     │
        │  - CAUTION  → A→A, B→C, C→C             │
        │  - WATCH    → A+→A+, A→A, B→C, C→C      │
        │  - CLEAR    → (no change)                │
        │                                          │
        │  Output: Grade (A+, A, B, C)             │
        │  ONLY A+ & A → allowed to trade          │
        └──────────────────────────────────────────┘
                    ▼
        ┌──────────────────────────────────────────┐
        │  ⚠️ RISK MANAGEMENT                       │
        │  (CAN WE ACTUALLY TRADE THIS?)           │
        │  File: risk/manager.py                    │
        ├──────────────────────────────────────────┤
        │  Check 1: Daily Loss Limit               │
        │  - Have we lost > 8% today? → BLOCK ALL │
        │                                          │
        │  Check 2: Open Position Limit            │
        │  - Can't have > 3 open trades            │
        │                                          │
        │  Check 3: Position Sizing by Grade       │
        │  ─────────────────────────────────────  │
        │  A+ → Trade 10% of capital               │
        │  A  → Trade 5% of capital                │
        │  B  → Trade 2% of capital                │
        │  C  → Trade 0% (skip)                    │
        │  BLACKOUT → Trade 0% (skip)              │
        │                                          │
        │  Check 4: Stop Loss Enforcement         │
        │  - Every trade MUST have SL              │
        │  - Trailing SL enabled                   │
        │                                          │
        │  Output: APPROVED or REJECTED            │
        │  If approved:                            │
        │    {                                     │
        │      "symbol": "NIFTY",                  │
        │      "quantity": 2,    # Based on capital│
        │      "side": "BUY",                      │
        │      "entry": 23450,                     │
        │      "target": 23500,                    │
        │      "stop": 23400,                      │
        │    }                                     │
        └──────────────────────────────────────────┘
                    ▼
        ┌──────────────────────────────────────────┐
        │  📍 PLACE ORDER                          │
        │  File: core/order_manager.py              │
        ├──────────────────────────────────────────┤
        │  NIFTY50 FUTURES ONLY                    │
        │  ─────────────────────────────────────  │
        │  Symbol: NIFTY50                         │
        │  Token: 26000                            │
        │  Exchange: NSE                           │
        │  Product: MIS (Margin Intraday)          │
        │  Expiry: SAME DAY (auto-exit 15:25)      │
        │                                          │
        │  Send to Broker:                         │
        │  - Shoonya RestAPI (paper or live)       │
        │                                          │
        │  Get Back:                               │
        │  - Order ID                              │
        │  - Fill price                            │
        │  - Quantity filled                       │
        │                                          │
        │  Alert sent to:                          │
        │  - Telegram Bot (via aiohttp)            │
        │  - Log file (for backtesting)            │
        └──────────────────────────────────────────┘
                    ▼
        ┌──────────────────────────────────────────┐
        │  📈 TRACK POSITION                       │
        │  File: core/order_manager.py              │
        ├──────────────────────────────────────────┤
        │  Every tick (5 min):                      │
        │  - Check current P&L                      │
        │  - Check if target reached → Exit BUY    │
        │  - Check if SL breached → Exit at loss   │
        │  - Check trailing SL → Move SL up/down   │
        │  - Broadcast updates to Telegram         │
        │                                          │
        │  Daily close (15:25):                    │
        │  - Force close ALL positions             │
        │  - Send end-of-day report                │
        └──────────────────────────────────────────┘
```

---

## 🎯 **Key Files & Their Roles**

| File | Role | Key Function | Called By |
|------|------|--------------|-----------|
| **main.py** | Bot entry point | Initialize, run event loop | User CLI |
| **master/controller.py** | Orchestrator | morning_setup(), tick(), end_of_day() | main.py |
| **slaves/smc_slave.py** | Institutional entry detector | _find_order_blocks(), _find_fvgs() | master/controller |
| **slaves/orb_slave.py** | Breakout detector | check_breakout() | master/controller |
| **slaves/expiry_slave.py** | Options expiry specialist | Thursday power hour logic | master/controller |
| **strategy/sr_engine.py** | Support/Resistance | Level detection & bounces | master/controller |
| **strategy/breakout_engine.py** | Pattern recognition | Chart patterns | master/controller |
| **strategy/market_regime.py** | Market state checker | check_date() enum BLACKOUT/CAUTION etc | signal.py grader |
| **strategy/signal.py** | Signal grader | Confluence scoring, confluencing | risk/manager |
| **risk/manager.py** | Position sizer | can_trade(), position_size() | master/controller |
| **core/order_manager.py** | Order executor | place_order(), close_position() | risk/manager |

---

## ⚙️ **Configuration Flow**

```
┌──────────────────────┐
│  config.py           │
├──────────────────────┤
│ NIFTY_TOKEN="26000"  │  ← HARDCODED
│ EXCHANGE="NSE"       │     (Can't change at runtime)
│ CAPITAL=10000        │
│ MAX_OPEN_TRADES=3    │
│ DAILY_LOSS_LIMIT=8%  │
└──────────────────────┘
        ↑
        │ (Loads env vars from)
        │
   .env file (or .env.example)
   
   DATABASE: event_calendar.json
   (Hardcoded events for 2026)


MISSING:
  - Multi-symbol config
  - Product type selector (FUTURES vs OPTIONS vs EQUITY)
  - Dynamic instrument registry
  - Time-based exit logic (day/swing/positional)
```

---

## 📍 **WHERE IS EACH DECISION MADE?**

### **1. Institutional Entry?** 
🎯 **Answer:** `slaves/smc_slave.py` lines 130-230
- Order Blocks: Last opposing candle before 2x avg move
- Fair Value Gaps: 3-candle imbalance patterns

### **2. Market State (Trading Window)?**
🎯 **Answer:** `strategy/market_regime.py` lines 250-350
- Event calendar: India (RBI, Budget, Expiry, Results) + US (CPI, NFP, Powell)
- Returns: BLACKOUT / CAUTION / WATCH / CLEAR / CRITICAL_OVERNIGHT
- Position scaling: 0.4 - 1.0 multiplier

### **3. Which Domain/Instrument to Trade?**
🎯 **Answer:** `config.py` lines 40-43 (HARDCODED)
- Only NIFTY50 (token 26000, NSE)
- Only 09:15-15:25 trading window
- Only daily expiry (MIS product)
- ❌ NOT DYNAMIC - can't change at runtime

### **4. Which Product Type (OPTION/SWING/etc)?**
🎯 **Answer:** ❌ NOT IMPLEMENTED
- ExpirySlave is hardcoded for OPTIONS (Thursday only)
- No flag system for product type
- No swing trade duration logic
- No options Greeks/IV tracking
- All strategies assume DIRECT INDEX (no derivatives)

---

## 🚀 **Next Steps to Extend Architecture**

### **For Multi-Instrument Support:**
```python
# Add to config.py or instruments.db
TRADEABLE_SYMBOLS = ["NIFTY", "BANKNIFTY", "FINNIFTY"]
```

### **For Product Type Support:**
```python
# Create: strategy/product_classifier.py
class ProductType(Enum):
    FUTURES = "FUTURES"
    OPTIONS = "OPTIONS"
    EQUITY = "EQUITY"

def identify_product(signal) -> ProductType:
    if "expiry" in signal.reason.lower():
        return ProductType.OPTIONS
    else:
        return ProductType.FUTURES
```

### **For Trade Duration:**
```python
# Create: strategy/trade_type.py
class TradeType(Enum):
    DAY_TRADE = "< 30 min"
    SWING = "1-5 days"
    POSITIONAL = "> 5 days"

def classify(signal_source) -> TradeType:
    if signal_source == "ORB":
        return TradeType.DAY_TRADE
    elif signal_source == "SMC":
        return TradeType.SWING        # Could hold overnight
    else:
        return TradeType.POSITIONAL   # Long thesis
```

This is the current architecture. Got it clear? 🎯

