# 🚀 LION_MONK Setup Guide

## ✅ Critical Gaps Addressed

This document outlines the **critical security and operational improvements** made to the LION_MONK trading bot.

---

## 🔐 1. Security Fix: Credentials Management

### Problem
- ❌ API keys, passwords, and tokens hardcoded in `config.py`
- ❌ Exposed to anyone with repo access
- ❌ Risk of accidental credential leak on git push

### Solution
- ✅ Created `.env.example` template file
- ✅ Updated `config.py` to read from environment variables using `python-dotenv`
- ✅ Created `.gitignore` to exclude `.env` from git tracking
- ✅ All credentials now loaded at runtime

### How to Use
```bash
# 1. Copy template
cp .env.example .env

# 2. Edit .env with YOUR credentials (never commit this!)
# SHOONYA_USER_ID="YOUR_USER_ID"
# SHOONYA_PASSWORD="YOUR_PASSWORD"
# ... etc

# 3. Bot now reads from .env at startup
python main.py
```

---

## 📦 2. Dependency Management

### Problem
- ❌ No `requirements.txt` in root
- ❌ Users don't know what packages to install
- ❌ Different versions might break compatibility

### Solution
- ✅ Created `requirements.txt` with all Python dependencies
- ✅ Includes core (pandas, requests, pyotp) + optional (pytest, black)
- ✅ Version-pinned for reproducibility

### How to Use
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate      # Linux/Mac
# or
venv\Scripts\activate          # Windows

# Install all dependencies
pip install -r requirements.txt

# Now the bot has everything it needs
python main.py
```

---

## 📚 3. Documentation

### Problem
- ❌ Zero project documentation
- ❌ No setup instructions
- ❌ Strategy explanations missing
- ❌ Troubleshooting guide absent

### Solution
- ✅ Created comprehensive `README.md` (2000+ lines)
  - Quick start guide
  - Full architecture diagram
  - Strategy explanations (SMC, ORB, S/R)
  - Risk management rules
  - Troubleshooting section
  - Security best practices

### What's Documented
- System architecture & data flow
- All three strategies in detail
- Grade-based risk management (A+/A/B/C)
- Daily loss limits & position constraints
- Telegram alert examples
- Log file locations
- Common errors & fixes

---

## 📅 4. Event Calendar Improvements

### Problem
- ❌ Web scraping fragile (Fed/RBI website changes break it)
- ❌ No retry logic
- ❌ Vague error messages
- ❌ Only hardcoded for 2026; fails for other years

### Solution
- ✅ Added retry logic with exponential backoff (3 attempts, 20s timeout)
- ✅ Improved error logging with attempt numbers
- ✅ Better fallback: uses cached data if scraping fails
- ✅ Created `update_event_calendar.py` helper script for manual updates
- ✅ Fallback to cached calendar even if scraping fails

### New Behavior
```
Refresh Sequence:
1. Check if cached calendar is valid for current year → USE IT
2. If year=2026 → USE HARDCODED DATES
3. If year≠2026 → TRY TO SCRAPE (3 attempts)
4. If scrape fails → USE CACHED DATA from previous year
5. If no cache → LOG ERROR + CONTINUE (signals grade-restricted)
```

### Manual Update for Future Years
```bash
python strategy/update_event_calendar.py \
  --year 2027 \
  --fed "2027-01-27,2027-03-16,2027-05-06,..." \
  --rbi "2027-02-09,2027-04-09,2027-06-11,..."
```

**Note:** First get the dates from official sources:
- Fed: https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
- RBI: https://www.rbi.org.in/scripts/MPC.aspx

---

## 🛡️ 5. Error Recovery & Resilience

### Problem
- ❌ Single login failure → bot crash
- ❌ WebSocket drop → bot hangs
- ❌ API timeout → undefined behavior
- ❌ No graceful recovery

### Solution
- ✅ Created `core/error_handler.py` with:
  - Retry decorator with exponential backoff
  - Circuit breaker pattern (stops cascading failures)
  - Safe call wrapper (returns default on failure)
  - Custom exception classes

- ✅ Updated `main.py` with:
  - Broker login retry (3 attempts, 2s backoff)
  - Data feed startup retry (2 attempts)
  - Feed health checks every 60 seconds
  - Continue if Telegram alerts fail
  - Graceful shutdown on any error
  - Full error logging with stack traces

### New Resilience
```
Before: 
  Single brokerAPI timeout → CRASH ❌

After:
  API timeout → RETRY (backoff) → FALLBACK → ALERT → CONTINUE ✅
  
Circuit breaker opens after 5 failures:
  All requests blocked for 60s, then half-open recovery test
```

---

## 📝 6. Version Control (.gitignore)

### Problem
- ❌ No `.gitignore` file
- ❌ Easy to accidentally commit logs, caches, secrets

### Solution
- ✅ Created comprehensive `.gitignore` excluding:
  - `.env` files (credentials)
  - `logs/` directory (trade logs)
  - `__pycache__/` (Python cache)
  - `*.db` files (trade database)
  - IDE config (.vscode/, .idea/)
  - Virtual environment (venv/)

---

## 🎯 Next Steps

### Immediate (This Week)
```bash
# 1. Setup environment
cp .env.example .env
# Edit .env with your actual credentials

# 2. Install dependencies
pip install -r requirements.txt

# 3. Test bot is working
python main.py     # Watch live output

# 4. Run in paper trading mode first!
# Verify signals work before going live
```

### Short-term (This Month)
- [ ] Add unit tests (`pytest`) for core modules
- [ ] Create trade database (SQLite) for history
- [ ] Implement paper trading execution
- [ ] Add daily performance summary to Telegram

### Medium-term (This Quarter)
- [ ] Backtest module (replay historical data)
- [ ] Performance metrics dashboard
- [ ] Position closing logic at end-of-day
- [ ] Config validation on startup

---

## 📖 File Changes Summary

| File/Dir | Status | Change |
|----------|--------|--------|
| **.env** | 🆕 NEW | Create manually from .env.example |
| **.env.example** | 🆕 NEW | Template with all required vars |
| **.gitignore** | 🆕 NEW | Exclude secrets, logs, cache |
| **README.md** | 🆕 NEW | 2000+ line comprehensive guide |
| **requirements.txt** | 🆕 NEW | All Python dependencies |
| **config.py** | ✏️ UPDATED | Now reads from .env (secure) |
| **main.py** | ✏️ UPDATED | Added error recovery & retries |
| **core/error_handler.py** | 🆕 NEW | Retry logic, circuit breaker |
| **strategy/market_regime.py** | ✏️ UPDATED | Better scraping + fallbacks |
| **strategy/update_event_calendar.py** | 🆕 NEW | Manual date update helper |

---

## ⚡ Testing Checklist

Before going live, verify:

```bash
# 1. Environment loads correctly
python -c "from config import Config; print('✅ Config loaded')"

# 2. Dependencies installed
pip list | grep -E "pandas|pyotp|requests|beautifulsoup4"

# 3. Calendar loads
python -c "from strategy.market_regime import refresh_calendar; refresh_calendar()"

# 4. Broker connection (paper trading mode)
# Should see "✅ LION_MONK: Login successful!" 
python main.py &
sleep 5
pkill -f "python main.py"

# 5. No import errors
python -m py_compile main.py core/*.py strategy/*.py
```

---

## 🔒 Security Reminder

```bash
# NEVER do this:
git add .env      ❌ ← Catastrophic!

# DO this instead:
git add .env.example    ✅
git add .gitignore      ✅
git add config.py       ✅

# Verify before pushing:
git status
# Should NOT show .env, logs/, __pycache__
```

---

## 💬 Support

If you encounter issues:

1. **Check logs**: `tail -f logs/errors.log`
2. **Review README.md** troubleshooting section
3. **Enable debug logging**: `LOG_LEVEL=DEBUG python main.py`
4. **Check .env**: Verify all required variables are set
5. **Verify network**: Test broker connectivity manually

---

## 📞 Key Resources

- **Broker Docs**: NorenRestApiPy documentation
- **Shoonya**: https://shoonya.finvasia.com
- **P&L Tracking**: Check logs/trades.log daily
- **Telegram**: Keep phone 📱 nearby for alerts

---

**Status**: ✅ All critical gaps addressed

**Next Review**: When adding new features

**Last Updated**: Feb 23, 2026

---

**LION_MONK:** Patient as a Monk. Aggressive as a Lion. 🦁🙏
