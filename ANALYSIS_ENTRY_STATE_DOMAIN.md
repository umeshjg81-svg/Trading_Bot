# 🎯 LION_MONK Code Analysis: Institutional Entry, State & Domain Identification

## Quick Overview

Your bot has **3 main components** for decision-making:

1. **Institutional Entry Detection** → `slaves/smc_slave.py` (Order Blocks & FVGs)
2. **Market State/Regime Detection** → `strategy/market_regime.py` (BULLISH/BEARISH/WATCH/BLACKOUT)
3. **Domain/Instrument Selection** → `config.py` (currently HARDCODED to NIFTY)

---

## 1️⃣ **INSTITUTIONAL ENTRY IDENTIFICATION**

### File: [slaves/smc_slave.py](slaves/smc_slave.py)

Institutional entry is identified through **Smart Money Concepts (SMC)** using two methods:

### **Method A: Order Blocks (OB)**

**What is it?** The last candle in the opposite direction before a strong institutional move.

```python
def _find_order_blocks(self, df: pd.DataFrame) -> list:
    """
    Order Block = last opposing candle before strong impulsive move
    
    Bullish OB: 
        1. Price consolidated down (bearish candle)
        2. Then STRONG move up (institutional buying)
        3. Signal: Return to OB zone = BUY opportunity
    
    Bearish OB:
        1. Price consolidated up (bullish candle)  
        2. Then STRONG move down (institutional selling)
        3. Signal: Return to OB zone = SELL opportunity
    """
    
    for i in range(2, len(data) - 2):
        move_size = abs(closes[i+1] - closes[i])      # Size of move
        avg_move  = abs(np.diff(closes)).mean()       # Average candle size
        
        # Strong move = 2x average candle (institution flowing)
        if move_size < avg_move * 2:
            continue  # Too weak, likely retail
        
        # ✅ BULLISH ORDER BLOCK FOUND
        if closes[i] < opens[i] and closes[i+1] > opens[i+1]:
            obs.append({
                "type"     : "bullish",
                "high"     : highs[i],   # Top of consolidation zone
                "low"      : lows[i],    # Bottom of consolidation zone
                "strength" : round(move_size / avg_move, 1),  # How strong was the move?
            })
        
        # ✅ BEARISH ORDER BLOCK FOUND
        elif closes[i] > opens[i] and closes[i+1] < opens[i+1]:
            obs.append({
                "type"     : "bearish",
                "high"     : highs[i],
                "low"      : lows[i],
                "strength" : round(move_size / avg_move, 1),
            })
    
    return obs
```

**Example:**
```
Chart visualization:
   
   ↑          ← Strong institutional BUY (2x avg candle size)
   □ □ □ ← Last bearish candle = BULLISH ORDER BLOCK
   ▬ ▬      (When price returns here → institutional smart money re-enters)
```

---

### **Method B: Fair Value Gaps (FVG)**

**What is it?** Price imbalance left after quick moves (market didn't fill the gap).

```python
def _find_fvgs(self, df: pd.DataFrame) -> list:
    """
    Fair Value Gap = 3-candle pattern with price imbalance
    
    Bullish FVG:
        Candle 1 (down)    — closes low
        Candle 2 (down)    — body doesn't overlap with candle 3
        Candle 3 (up)      — low is ABOVE candle 1's high
        → Gap created = unfilled = Supply zone to revisit
    
    Formula:
        if candle_1.high < candle_3.low:
            BULLISH FVG found (gap is supply zone to BUY into)
    """
    
    for i in range(len(data) - 2):
        # ✅ BULLISH FVG: Gap above
        if highs[i] < lows[i + 2]:  
            avg_gap = ((lows[i + 2] - highs[i]) / highs[i]) * 100
            if avg_gap > self.fvg_min_gap * 100:  # e.g., 0.2% minimum
                fvgs.append({
                    "type"    : "bullish",
                    "top"     : lows[i + 2],      # Resistance of gap
                    "bottom"  : highs[i],         # Support of gap
                    "gap_pct" : round(avg_gap, 2),
                })
        
        # ✅ BEARISH FVG: Gap below
        elif lows[i] > highs[i + 2]:
            avg_gap = ((lows[i] - highs[i + 2]) / lows[i]) * 100
            if avg_gap > self.fvg_min_gap * 100:
                fvgs.append({
                    "type"    : "bearish",
                    "top"     : lows[i],          # Resistance of gap
                    "bottom"  : highs[i + 2],     # Support of gap
                    "gap_pct" : round(avg_gap, 2),
                })
    
    return fvgs
```

**Example:**
```
Bullish FVG:
                    ← Candle 3 high (gap created)
                    (unfilled = smart money will return)
     [gap zone]     ← Prices will come back to fill
                    ← Candle 1 low (no overlap)
```

---

### **How Institutional Entry is CONFIRMED**

```python
def check(self, current_price: float, current_volume: float):
    """
    Signal triggers when price RETURNS to OB or FVG zone
    + volume confirmation (institutional activity)
    """
    
    if not self._in_allowed_window():
        return None  # SMC only active 09:45-11:30, 13:00-14:30
    
    # ─ Check Bullish Order Block ─────────────────────
    for ob in self._order_blocks:
        if ob["type"] == "bullish":
            # Price returned to zone + volume spike = institutional re-entry
            if ob["low"] <= current_price <= ob["high"]:
                vol_ratio = current_volume / (self._avg_volume + 1e-9)
                
                if vol_ratio > self.vol_multiplier:  # Volume confirmation!
                    return Signal(
                        symbol = self.symbol,
                        side   = "BUY",                      # Bullish OB
                        entry  = current_price,
                        target = ob["high"] * 1.01,         # Target above OB
                        stop   = ob["low"] * 0.999,         # Stop below OB
                        reason = f"SMC Bullish OB (strength:{ob['strength']})",
                        source = "SMC",
                    )
```

---

## 2️⃣ **MARKET STATE/REGIME IDENTIFICATION**

### File: [strategy/market_regime.py](strategy/market_regime.py)

The bot identifies **5 market states** based on economic events and timing:

### **Regime Types**

```python
BLACKOUT  = "BLACKOUT"          # 🚫 DO NOT TRADE
            # Triggered by: RBI Rate decision, FOMC decision, Budget, FY-end
            # Impact: No signals allowed at all
            # Duration: Only on the day itself

CAUTION   = "CAUTION"           # ⚠️ ONLY A+ SIGNALS ALLOWED
            # Triggered by: Day before major event
            # Impact: B & A signals auto-downgraded to C (skip)
            # Only A+ (confluence + high quality) passes

WATCH     = "WATCH"             # 👀 WATCH MODE - NO B SIGNALS
            # Triggered by: Result season, Post-Powell speech volatility tail
            # Impact: B signals blocked (too weak for uncertainty)
            # A & A+ allowed

CLEAR     = "CLEAR"             # ✅ NORMAL - ALL SIGNALS ALLOWED
            # Triggered by: No major events near
            # Impact: A+, A, B grades all trade normally

CRITICAL_OVERNIGHT = "CRITICAL_OVERNIGHT"  # 🌙 GAP RISK
            # Triggered by: T+1 after US CPI/NFP release
            # Impact: Position size scaled down 50% (gap risk)
```

### **How State is DETECTED**

```python
class CombinedEventChecker:
    """
    Checks BOTH India events AND US macro events
    Returns: highest severity impact + all events
    """
    
    def check_date(self, d: date) -> dict:
        # ─ India Calendar ──────────────────────────────
        if d == RBI_DECISION_DATE:
            return {
                "impact": "BLACKOUT",           # Don't trade at all
                "events": ["🏦 RBI MPC Decision — TODAY"],
            }
        
        if d == (one_day_before(RBI_DECISION)):
            return {
                "impact": "CAUTION",            # Only A+ allowed
                "events": ["⚠️ RBI Decision — TOMORROW"],
            }
        
        # ─ US Macro Calendar ────────────────────────────
        if d == US_CPI_RELEASE_DATE:
            # Release at 18:00 IST (after market closes 15:30)
            # So intraday trades OK but overnight = risky
            return {
                "impact": "HIGH",
                "events": ["📊 US CPI releases TODAY at 18:00 IST"],
                "position_scale": 0.65,         # Reduce position size
            }
        
        if d == (day_after(US_CPI)):
            # T+1 open has gap risk (price gapped overnight on news)
            return {
                "impact": "CRITICAL_OVERNIGHT",
                "position_scale": 0.50,         # Scale down 50%!
                "events": ["📊 US CPI gap risk at open"],
            }
        
        return {
            "impact": "CLEAR",                  # Normal day
            "events": [],
        }
```

### **Regime Decision Flow**

```
                    Start: New trading day
                           ↓
                Check market regime
                           ↓
        ┌─────────────┬─────────────┬─────────────┐
        ↓             ↓             ↓             ↓
    BLACKOUT      CAUTION       WATCH         CLEAR
    (RBI/FOMC)    (Day before)   (Result      (Normal)
                                 season)
        ↓             ↓             ↓             ↓
    ❌ SKIP       Only A+        No B's    All grades
    all trades   allowed       allowed    allowed
```

---

## 3️⃣ **DOMAIN/INSTRUMENT IDENTIFICATION** ⚠️

### File: [config.py](config.py)

**Current Status: HARDCODED (NOT DYNAMIC)**

```python
class Config:
    # ── Instruments ──
    NIFTY_TOKEN  = "26000"    # ← HARDCODED
    EXCHANGE     = "NSE"      # ← HARDCODED
```

### What This Means:

```
✅ Currently Traded:
   - NIFTY 50 INDEX FUTURES
   - Symbol: NIFTY50
   - Token: 26000
   - Exchange: NSE
   - Type: Index futures (not options, not swing, only index)

❌ NOT Traded:
   - Individual stocks
   - NIFTY Options (CE/PE)
   - Bank NIFTY
   - Swing trades (multi-day holds)
   - Longer timeframes
```

### **How to Add More Instruments**

You would need to:

```python
# Option 1: Add to config.py (static)
class Config:
    INSTRUMENTS = {
        "NIFTY": {"token": "26000", "exchange": "NSE", "type": "INDEX"},
        "BANKNIFTY": {"token": "26009", "exchange": "NFO", "type": "INDEX"},
        "TCS": {"token": "12345", "exchange": "NSE", "type": "STOCK"},  
    }

# Option 2: Add to database (dynamic)
# instruments.db would store:
# symbol, token, exchange, type, allowed_strategies

# Option 3: Add logic to identify TYPE at runtime
def identify_instrument(token):
    if token == "26000":
        return {"name": "NIFTY", "type": "INDEX", "tradable_type": "FUTURES"}
    elif token.endswith("CE") or token.endswith("PE"):
        return {"name": "NIFTY_OPTION", "type": "OPTION", "strategy": "DIRECTIONAL"}
```

---

## 4️⃣ **TRADE TYPE IDENTIFICATION** ⚠️ (MISSING)

### Current Gap: NO CODE FOR IDENTIFYING TRADE TYPES

Your bot does NOT differentiate between:

```
❌ MISSING: Option vs Swing vs Day vs Positional identification

Currently:
├── Only DAY TRADES (positions close at 15:25)
├── Only on INDEX (NIFTY)
├── Only FUTURES (not options)
└── Only INTRADAY (no multi-day holds)

What's MISSING:
├── OPTION identification (CE/PE, Greeks, IV tracking)
├── SWING TRADE logic (hold 2-5 days)
├── MOMENTUM TRADE logic (1-3 candles, fast exit)
├── POSITIONAL logic (hold weeks/months)
├── STOCK identification (individual equities)
└── MULTI-LEG strategies (spreads, straddles)
```

---

## 📊 **DECISION FLOWCHART**

```
              BOT STARTUP
                  ↓
        ┌─────────────────────┐
        │  LOAD BUY RULES     │
        │  (Institutional?)   │
        ├─────────────────────┤
        │ 1. SMC: OB/FVGs?    │
        │ 2. ORB: 1st hour?   │
        │ 3. S/R: Bounce?     │
        └─────────────────────┘
                  ↓
        ┌─────────────────────┐
        │  CHECK MARKET STATE │
        ├─────────────────────┤
        │ - RBI/FOMC today?   │
        │ - UK CPI/NFP?       │
        │ - Expiry week?      │
        └─────────────────────┘
                  ↓
        ┌─────────────────────┐
        │  GENERATE SIGNALS   │
        │  (If regime allows) │
        │                     │
        │  ✅ BULLISH OB @ P  │
        │  ✅ BEARISH FVG @ Q │
        └─────────────────────┘
                  ↓
        ┌─────────────────────┐
        │  GRADE SIGNALS      │  <- signal.py
        │                     │
        │  A+ (high quality)  │
        │  A  (good quality)  │
        │  B  (acceptable)    │
        │  C  (skip)          │
        └─────────────────────┘
                  ↓
        ┌─────────────────────┐
        │  RISK MANAGEMENT    │  <- risk/manager.py
        │                     │
        │  - Can trade?       │
        │  - Position size?   │
        │  - Daily limits?    │
        └─────────────────────┘
                  ↓
        ┌─────────────────────┐
        │  PLACE ORDER        │  <- core/order_manager.py
        │                     │
        │  NIFTY FUTURES      │
        │  (INDEX ONLY)       │
        └─────────────────────┘
```

---

## 🎯 **Summary Table**

| Component | File | Status | Details |
|-----------|------|--------|---------|
| **Institutional Entry** | `slaves/smc_slave.py` | ✅ COMPLETE | Order Blocks + FVGs detected |
| **Market State** | `strategy/market_regime.py` | ✅ COMPLETE | BULLISH/WATCH/BLACKOUT/CAUTION/CLEAR |
| **Domain/Instrument** | `config.py` | ⚠️ HARDCODED | Only NIFTY (token 26000) |
| **Trade Type** | ❌ MISSING | ❌ NOT IMPLEMENTED | No option/swing/positional logic |
| **Timeframe** | All strategies | ✅ 5-MIN | All candles are 5 minutes |
| **Market Hours** | `main.py` | ✅ 09:15-15:25 | Daily expiry only |

---

## 🔥 **What Would You Add Next?**

To make the bot **multi-domain & multi-type**, you'd add:

### **1. Instrument Registry** (NEW)
```python
# strategy/instruments.py
INSTRUMENTS = {
    "NIFTY": {
        "token": "26000",
        "type": "INDEX",
        "product": ["FUTURES", "OPTIONS"],
        "strategies": ["SMC", "ORB", "EXPIRY"],
    },
    "BANKNIFTY": {
        "token": "26009",
        "type": "INDEX",
        "product": ["FUTURES", "OPTIONS"],
        "strategies": ["SMC", "ORB"],
    },
    "TCS": {
        "token": "1000001",
        "type": "STOCK",
        "product": ["EQUITY"],
        "strategies": ["S/R", "BREAKOUT"],
    },
}

def get_instrument(symbol: str) -> dict:
    return INSTRUMENTS.get(symbol)
```

### **2. Trade Type Identifier** (NEW)
```python
# strategy/trade_classifier.py
from enum import Enum

class TradeType(Enum):
    DAYTRADE = "DAYTRADE"        # < 30 min
    MOMENTUM = "MOMENTUM"         # 30 min - 4 hours
    SWING = "SWING"              # 1-5 days
    POSITIONAL = "POSITIONAL"    # > 5 days

def classify_trade(entry_signal, symbol, timeframe):
    if symbol in ["NIFTY", "BANKNIFTY"]:
        if "ORB" in entry_signal.source:
            return TradeType.DAYTRADE       # ORB = quick scalp
        elif "SMC" in entry_signal.source:
            return TradeType.MOMENTUM        # SMC = trend follow
        elif "EXPIRY" in entry_signal.source:
            return TradeType.DAYTRADE       # Expiry = power hour
    
    elif symbol in ["TCS", "INFY", "RELIANCE"]:
        return TradeType.SWING              # Stocks = hold 2-5 days
    
    return TradeType.POSITIONAL
```

### **3. Product Type Handler** (NEW)
```python
# core/product_handler.py
class ProductHandler:
    """Routes orders based on FUTURES vs OPTIONS vs EQUITY"""
    
    def can_trade(self, signal, product_type):
        if product_type == "FUTURES":
            return True  # All strategies work
        
        elif product_type == "OPTIONS":
            # Check Greeks, IV rank, decay
            if signal.grade != "A+":
                return False  # Only best signals for options
        
        elif product_type == "EQUITY":
            # Check liquidity, volume
            pass
```

---

## 📝 **Key Insights**

The bot currently:

1. ✅ **Identifies institutional entry** through SMC (Order Blocks & FVGs)
2. ✅ **Identifies market state** through event calendar (BLACKOUT/CAUTION/WATCH/CLEAR)
3. ⚠️ **Hardcodes instruments** (only NIFTY, 09:15-15:25, daily expiry)
4. ❌ **Does NOT identify** trade types (no option/swing/positional logic)

To extend it, you'd add:
- Multi-instrument configuration
- Trade type classifier (DAY / SWING / POSITIONAL)
- Product handler (FUTURES / OPTIONS / EQUITY)
- Time-based logic (hold duration, exit rules)

Would you like me to build any of these components? 🚀

