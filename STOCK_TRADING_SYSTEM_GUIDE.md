"""
📚 STOCK TRADING SYSTEM - Integration Guide
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

This document explains how all stock trading modules work together.

FILES CREATED:
  1. strategy/sector_screener.py     — Scan sector indices for strength
  2. strategy/stock_filter.py        — Filter tradeable stocks by liquidity
  3. strategy/stock_analyzer.py      — Run SMC/ORB signals on individual stocks
  4. core/stock_position_manager.py  — Manage multiple stock positions
  5. master/stock_trading_master.py  — Orchestrator (brings it all together)
  6. config.py (UPDATED)             — Added stock trading parameters

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🏗️ ARCHITECTURE OVERVIEW

At market open (09:15):
┌─────────────────────────────────────────────────────┐
│ Step 1: SECTOR SCREENER                             │
│ ├─ Scan 8 sector indices (NIFTY IT, BANK, etc.)    │
│ ├─ Calculate % change since open                    │
│ ├─ Return: List of UP sectors                       │
│ │  Output: ["IT", "PHARMA", "METALS"]               │
│ └─ Speed: 8 API calls, ~1 second                    │
└─────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────┐
│ Step 2: STOCK FILTER                                │
│ ├─ Get stocks from UP sectors                       │
│ │  (IT → ["TCS", "INFY", "WIPRO", "HCL", ...])     │
│ ├─ Fetch live quote for each stock                  │
│ ├─ Filter by:                                       │
│ │  - Volume > 1 lakh shares/day                     │
│ │  - Bid-Ask spread < 0.5%                          │
│ │  - Price > ₹10                                    │
│ │  - Liquidity score > 0.3                          │
│ │                                                   │
│ ├─ Return: Tradeable stocks only                    │
│ │  Output: {"IT": ["TCS","INFY"], "PHARMA": [..]}   │
│ └─ Speed: ~30-50 API calls, ~5-7 seconds            │
└─────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────┐
│ Step 3: STOCK ANALYZER                              │
│ ├─ Fetch 50 x 5-min candles for each stock          │
│ ├─ Run SMC detection:                               │
│ │  - Find Order Blocks (OB)                         │
│ │  - Find Fair Value Gaps (FVG)                     │
│ ├─ Run ORB detection (breakout)                     │
│ ├─ Run S/R detection (support/resistance)           │
│ ├─ Score by confluence:                             │
│ │  - 4+ = A+ (strongest)                            │
│ │  - 3 = A                                          │
│ │  - 2 = B                                          │
│ │  - 1 = C (skip)                                   │
│ │                                                   │
│ ├─ Return: Buy signals with grades                  │
│ │  [{symbol: "TCS", grade: "A+", entry: 3500, ..}] │
│ └─ Speed: ~10-15 seconds for 20-30 stocks           │
└─────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────┐
│ Step 4: POSITION MANAGER                            │
│ ├─ For each A+ signal (highest quality):            │
│ │  1. Check capital available                       │
│ │  2. Calculate position size:                      │
│ │     A+ = ₹5,000                                   │
│ │     A  = ₹3,500                                   │
│ │     B  = ₹2,000                                   │
│ │  3. Calculate quantity = size / entry_price       │
│ │  4. Place MARKET order with broker                │
│ │  5. Track position: entry, P&L, target, stop      │
│ │                                                   │
│ ├─ Constraints:                                     │
│ │  - Max 3 open positions at once                   │
│ │  - Daily loss limit: -₹200 (-2%)                  │
│ │  - Every trade has mandatory SL                   │
│ │                                                   │
│ ├─ Return: Open positions                           │
│ │  [{symbol: "TCS", qty: 1, entry: 3500, ...}]     │
│ └─ Speed: ~1 second per order                       │
└─────────────────────────────────────────────────────┘

Every 5 minutes (during market hours):
┌─────────────────────────────────────────────────────┐
│ TICK: Update and Monitor                            │
│ ├─ Re-scan sectors (strength may change)            │
│ ├─ Check each open position:                        │
│ │  - If current_price >= target → SELL (exit)      │
│ │  - If current_price <= stop_loss → SELL (exit)   │
│ │  - Update live P&L                                │
│ ├─ If have freed capital (max 3):                   │
│ │  - Run new analysis                               │
│ │  - Open new position                              │
│ └─ Print status to console + Telegram               │
└─────────────────────────────────────────────────────┘

At market close (15:25):
┌─────────────────────────────────────────────────────┐
│ END OF DAY: Force close all positions                │
│ ├─ Close any remaining open positions               │
│ ├─ Calculate daily P&L                              │
│ ├─ Calculate win rate                               │
│ └─ Send summary report to Telegram                  │
└─────────────────────────────────────────────────────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💻 IMPLEMENTATION CHECKLIST

Phase 1: Core Modules (COMPLETED) ✅
  ✅ sector_screener.py     - Identify UP sectors
  ✅ stock_filter.py        - Find tradeable stocks
  ✅ stock_analyzer.py      - Generate buy signals
  ✅ stock_position_manager.py - Track positions
  ✅ stock_trading_master.py   - Orchestrate everything

Phase 2: Integration with Broker API (TODO)
  ❌ Implement sector index token lookup (NIFTY IT = "26017", etc.)
  ❌ Implement stock token lookup (TCS = "1", INFY = "2", etc.)
  ❌ Connect to Shoonya get_quotes() for live data
  ❌ Connect to Shoonya get_candles() for historical data
  ❌ Connect to Shoonya place_order() for order execution
  ❌ Implement paper trading (in-memory simulation)

Phase 3: Configuration (PARTIALLY DONE)
  ✅ config.py updated with stock parameters
  ❌ Create .env entries (add to .env.example too)
     ENABLE_STOCK_TRADING=true
     STOCK_CAPITAL=10000
     MAX_STOCK_POSITIONS=3
     ... (25 new env vars)

Phase 4: Main Bot Integration (TODO)
  ❌ Update main.py to initialize StockTradingMaster
  ❌ Replace or supplement existing NIFTY logic
  ❌ Balance between NIFTY index + stock trading

Phase 5: Testing (TODO)
  ❌ Write unit tests (pytest)
  ❌ Backtest on historical data
  ❌ Paper trade for 1 week before live

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚙️ CONFIGURATION EXAMPLE

In .env file:
─────────────────────────────────────────────────────
# Stock Trading System
ENABLE_STOCK_TRADING=true
STOCK_CAPITAL=10000
MAX_STOCK_POSITIONS=3
DAILY_STOCK_LOSS_LIMIT_PCT=0.02

# Position sizing by grade
STOCK_POSITION_SIZE_A_PLUS=5000
STOCK_POSITION_SIZE_A=3500
STOCK_POSITION_SIZE_B=2000
STOCK_POSITION_SIZE_C=0

# Filters
MIN_STOCK_VOLUME=100000
MAX_SPREAD_PCT=0.5

# Sectors
SECTOR_BULLISH_THRESHOLD=0.5
ENABLE_SECTOR_FILTERING=true
─────────────────────────────────────────────────────

In config.py (already added):
  All above env vars are automatically loaded
  Falls back to defaults if not set

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎯 CAPITAL ALLOCATION EXAMPLE

Available capital: ₹10,000

If 3 A+ signals triggered:
  Position 1: TCS  @ ₹5,000 → Qty = 5,000 / 3,500 = 1 share  ✓
  Position 2: INFY @ ₹3,500 → Qty = 3,500 / 2,800 = 1 share  ✓
  Position 3: PHARMA @ ₹2,000 → Qty = 2,000 / 1,200 = 1 share ✓
  ─────────────────────────────────────────────────
  Total deployed: ₹10,500 (using 105% on margin)

Wait, that's too much. Let me recalculate:

Careful allocation:
  Position 1 (A+):  ₹5,000
  Position 2 (A):   ₹3,000
  Position 3 (B):   ₹2,000
  ─────────────────────────
  Total: ₹10,000 ✓ (exactly capital)

Or conservative:
  Position 1 (A+):  ₹3,500
  Position 2 (A):   ₹3,500
  Position 3 (B):   ₹2,000
  ─────────────────────────
  Total: ₹9,000 ✓ (with ₹1k buffer)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 DAILY TRADING EXAMPLE

09:15 - Market opens
  └─ Sector scan: IT ↑1.2%, PHARMA ↑0.8%, BANK ↑0.3%
  └─ Filter: IT has 5 tradeable, PHARMA has 3, BANK has 4
  └─ Analysis: Found 8 signals
     - TCS: A+ grade (OB + ORB + SR)
     - INFY: A grade (OB + ORB)
     - SUNPHARMA: B grade (OB only)
     - (5 more)
  └─ Open positions:
     Position 1: TCS BUY 1 @ ₹3,500 | Target ₹3,550 (1.4%) | SL ₹3,450
     Position 2: INFY BUY 1 @ ₹3,500 | Target ₹3,570 (2.0%) | SL ₹3,420
     Position 3: SUNPHARMA BUY 1 @ ₹2,000 | Target ₹2,050 | SL ₹1,950

09:45
  └─ Check exits: none hit yet
  └─ Current P&L: +₹80 (all green)

10:00
  └─ TCS hits target ₹3,550 → EXIT +₹50 profit
  └─ New capital available (₹3,500)
  └─ Scan shows new opportunity: WIPRO A grade
  └─ Open Position 4: WIPRO BUY 1 @ ₹1,800

11:30
  └─ INFY hits SL ₹3,420 → EXIT -₹80 loss
  └─ SUNPHARMA still open: +₹15 P&L

14:00
  └─ All 4 positions green
  └─ WIPRO +₹50, SUNPHARMA +₹15
  └─ Daily P&L: +₹35

15:25
  └─ AUTO EXIT TIME
  └─ Close remaining: SUNPHARMA (+₹15), WIPRO (+₹50)
  └─ Final daily P&L: +₹35 (+0.35% on ₹10k)

End of day report:
  ✅ Total trades: 4
  ✅ Wins: 3 (TCS +₹50, WIPRO +₹50, SUNPHARMA +₹15)
  ❌ Losses: 1 (INFY -₹80)
  📊 Win rate: 75%
  💰 Daily profit: ₹35
  📈 Return: +0.35%

Next day: 10k + 35 = ₹10,035

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🚀 NEXT STEPS TO ACTIVATE

1. Update .env file with all stock trading parameters

2. Install/test broker API integration:
   - Confirm get_quotes() returns {ltp, bid, ask, volume}
   - Confirm get_candles() returns [open, high, low, close, volume]
   - Confirm place_order() creates orders

3. Update main.py to import & initialize StockTradingMaster

4. Run in PAPER_TRADING mode first:
   - Verify sector scanning works
   - Verify stock filtering works
   - Verify SMC signals are generated
   - Verify positions are tracked
   - Verify order placement in paper mode

5. Test for 1 week with small capital (₹1,000) to verify:
   - Win rate
   - Risk/reward
   - Capital preservation
   - System stability

6. Once confident, scale to full ₹10k capital

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚠️ IMPORTANT: CAPITAL PRESERVATION RULES

1. ✅ ALWAYS use stop loss (mandatory on every trade)
2. ✅ Max loss per trade = ₹500 (5% of position)
3. ✅ Max total daily loss = ₹200 (2% of capital)
4. ✅ If daily loss < -₹200, STOP TRADING (rest of day)
5. ✅ Never pyramid or average down (1 entry per signal only)
6. ✅ Close all positions at 15:25 (no overnight hold)
7. ✅ Track P&L meticulously

If you lose ₹200 today:
  Day 2: Trade only 2 positions instead of 3
  Day 3: If profit recovered, go back to 3
  Day 4+: If loss continues, reduce further

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

This system is designed for:
  ✅ Capital preservation (survive first, profit second)
  ✅ Low margin requirements (₹10k = 3 stocks, not 1 index contract)
  ✅ Diversification (3 stocks = lower risk than 1 index)
  ✅ Scalability (can add more sectors, stocks, product types later)
  ✅ Automation (minimal manual intervention required)

Good luck! 🦁

"""

# This is a documentation file, no code to execute
pass
