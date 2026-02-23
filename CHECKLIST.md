# ✅ LION_MONK Setup Checklist

**Complete this checklist to get your trading bot production-ready.**

---

## Phase 1: Security & Configuration ⏱️ 10 minutes

- [ ] **Read** [SETUP.md](SETUP.md) - 5 min introduction
  
- [ ] **Configure Credentials**
  ```bash
  cp .env.example .env
  code .env      # Edit with your credentials
  ```
  - [ ] Add `SHOONYA_USER_ID`
  - [ ] Add `SHOONYA_PASSWORD`
  - [ ] Add `SHOONYA_VENDOR_CODE`
  - [ ] Add `SHOONYA_API_KEY`
  - [ ] Add `SHOONYA_TOTP_SECRET`
  - [ ] Add `TELEGRAM_BOT_TOKEN`
  - [ ] Add `TELEGRAM_CHAT_ID`
  - [ ] (Optional) Adjust `CAPITAL`, `MAX_OPEN_TRADES`, `DAILY_LOSS_LIMIT_PCT`
  
- [ ] **Verify Credentials are Secure**
  ```bash
  # Make sure .env is NOT tracked by git
  git status          # Should NOT show .env
  grep -r "FN115324" --include="*.py"  # Should return NOTHING
  ```

---

## Phase 2: Environment Setup ⏱️ 15 minutes

- [ ] **Create Python Virtual Environment**
  ```bash
  # Windows:
  python -m venv venv
  venv\Scripts\activate
  
  # Linux/Mac:
  python3 -m venv venv
  source venv/bin/activate
  ```

- [ ] **Install Dependencies**
  ```bash
  pip install --upgrade pip
  pip install -r requirements.txt
  ```
  - Should complete without errors
  - Should see `Successfully installed ...`

- [ ] **Verify Installation**
  ```bash
  pip list | grep -E "pandas|requests|pyotp"
  # Should show versions of installed packages
  ```

---

## Phase 3: Validation ⏱️ 5 minutes

- [ ] **Run Setup Validator**
  ```bash
  python validate_setup.py
  ```
  - [ ] All 7 checks should show ✅
  - [ ] Message should say: "✅ SETUP COMPLETE"

- [ ] **Quick Import Test**
  ```bash
  python -c "from config import Config; print('✅ Config loaded')"
  python -c "from core.broker import Broker; print('✅ Broker imported')"
  python -c "from master.controller import MasterController; print('✅ Controller imported')"
  ```

---

## Phase 4: Test in Paper Trading ⏱️ 30 minutes

- [ ] **Start Bot in Paper Mode** (default)
  ```bash
  python main.py
  ```
  
- [ ] **Monitor Console Output**
  - [ ] See login success: `✅ LION_MONK: Login successful!`
  - [ ] See feed connected: `✅ LION_MONK: Live feed connected!`
  - [ ] See market regime: `Market regime is BULLISH/NEUTRAL/etc`
  - [ ] See live prices: `💹 Nifty: 23456.50 | ...`
  
- [ ] **Monitor for 5-10 minutes**
  - [ ] No errors in console
  - [ ] No errors in `logs/errors.log`
  - [ ] Telegram alerts are arriving (if trades generated)
  
- [ ] **Stop Bot Gracefully**
  ```bash
  # Press Ctrl+C
  # Should see: "⛔ LION_MONK stopping gracefully..."
  ```

- [ ] **Check Log Files**
  ```bash
  ls -lh logs/
  tail -100 logs/errors.log
  tail -100 logs/signals.log
  ```
  - Should see recent entries
  - Should see no ERROR lines (INFO/WARNING OK)

---

## Phase 5: Documentation Review ⏱️ 15 minutes (Important!)

- [ ] **Read Core Documentation**
  - [ ] [README.md](README.md) - Full user guide
    - [ ] Features section (understand capabilities)
    - [ ] Architecture section (understand flow)
    - [ ] Strategies section (understand 3 strategies)
    - [ ] Risk Management section (critical!)
    - [ ] Troubleshooting section (bookmark for later)

  - [ ] [SETUP.md](SETUP.md) - Configuration guide
    - [ ] All 6 critical gaps explained
    - [ ] Why each fix matters
    - [ ] Security reminders

- [ ] **Understand Risk Management** (Required)
  - [ ] Grades: A+ (10%), A (5%), B (2%), C (0%)
  - [ ] Daily loss limit: 8% → STOP
  - [ ] Max 3 simultaneous trades
  - [ ] Mandatory stop-loss required
  - [ ] Trailing stops after 2R profit

- [ ] **Understand Market Hours**
  - [ ] NSE trading: 09:15 - 15:25 IST (weekdays only)
  - [ ] Bot waits for market open
  - [ ] Bot closes all positions on market close

---

## Phase 6: Live Trading Preparation ⏱️ 10 minutes

- [ ] **Reduce Capital (Important!)**
  ```
  Edit .env:
  CAPITAL=1000     ← Start with small amount
  # NOT your full trading capital!
  ```

- [ ] **Enable Live Mode** (Only after testing!)
  ```
  Edit .env:
  PAPER_TRADING=False   ← WARNING: REAL MONEY!
  ```

- [ ] **Final Safety Checks**
  - [ ] Broker account has funds/margin
  - [ ] Telegram alerts working
  - [ ] No errors in validation
  - [ ] Paper trading ran for 1-2 weeks without crashes
  - [ ] Understand all 3 strategies
  - [ ] Understand risk management rules

- [ ] **Start Bot in Live Mode**
  ```bash
  python main.py
  ```
  - [ ] Monitor first 30 minutes closely
  - [ ] Watch for unexpected trades
  - [ ] Verify orders appear in broker dashboard

- [ ] **After Initial Trades**
  - [ ] Verify fills in broker account
  - [ ] Verify P&L tracking works
  - [ ] Monitor Telegram alerts
  - [ ] Check daily log summary (EOD)

---

## Phase 7: Ongoing Operations ⏱️ Daily

- [ ] **Before Market Open**
  - [ ] Start bot: `python main.py`
  - [ ] Monitor console: watch for login, feed, regime
  
- [ ] **During Market Hours**
  - [ ] Check Telegram for alerts (ideally on phone)
  - [ ] Don't micro-manage signals (trust the system!)
  - [ ] Only intervene if something breaks
  
- [ ] **After Market Close**
  - [ ] Bot auto-closes all positions (EOD)
  - [ ] Review daily P&L in Telegram summary
  - [ ] Check `logs/trades.log` for execution details
  - [ ] Stop bot: `Ctrl+C`

- [ ] **Weekly Review**
  - [ ] Count win trades vs loss trades
  - [ ] Check total P&L for week
  - [ ] Review logs for any errors
  - [ ] Verify all trades had stop-losses

- [ ] **Monthly Review**
  - [ ] Calculate win rate %
  - [ ] Average profit per winning trade
  - [ ] Average loss per losing trade
  - [ ] Daily max drawdown
  - [ ] Decide: continue or optimize?

---

## Phase 8: Maintenance ⏱️ Monthly

- [ ] **Update Event Calendar** (Jan 1 each year)
  ```bash
  # Get dates from:
  # - Fed: https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
  # - RBI: https://www.rbi.org.in/scripts/MPC.aspx
  
  python strategy/update_event_calendar.py \
    --year 2027 \
    --fed "2027-01-27,..." \
    --rbi "2027-02-09,..."
  ```

- [ ] **Rotate API Keys** (Every 3-6 months)
  - [ ] Generate new API key in broker dashboard
  - [ ] Update `.env` with new key
  - [ ] Delete old keys from broker

- [ ] **Review & Backup Logs** (Monthly)
  ```bash
  # Archive old logs to avoid huge files
  mkdir -p logs/archive
  mv logs/*.log-* logs/archive/
  ```

- [ ] **Check Python Dependencies** (Every 3 months)
  ```bash
  pip list --outdated
  # Consider updating non-critical packages
  # Test in paper mode first!
  ```

---

## ⚠️ CRITICAL SAFETY RULES

**Never ignore these:**

- [ ] ❌ Never hardcode credentials → Always use `.env`
- [ ] ❌ Never skip stop-losses → Always set them
- [ ] ❌ Never trade beyond daily limit → Bot auto-stops at 8% loss
- [ ] ❌ Never hold overnight without plan → Review event calendar
- [ ] ❌ Never increase capital too fast → Grow slowly
- [ ] ❌ Never disable error checking → Keep circuit breakers ON
- [ ] ❌ Never skip paper trading → Test 2+ weeks first

**If ANY of these happen, STOP and investigate:**
- [ ] Consecutive losses (3+ losses in a row)
- [ ] Telegram alerts stop arriving
- [ ] Console errors while trading
- [ ] Orders not filling in live mode
- [ ] P&L tracking seems wrong
- [ ] Market regime stuck on same value

---

## 📞 Troubleshooting Quick Links

| Problem | Solution |
|---------|----------|
| Bot won't start | Run `python validate_setup.py` |
| Broker login fails | Check credentials in `.env` |
| No live prices | Check internet; restart bot |
| Telegram not sending | Check bot token and chat ID |
| Calendar errors | Calendar will fallback gracefully |
| Weekly losses | Review strategy fit for current market |
| Bot keeps crashing | Enable `LOG_LEVEL=DEBUG` and check logs |

---

## 🎯 Success Criteria

Your setup is **COMPLETE** when:

- ✅ `validate_setup.py` returns all 7 checks passed
- ✅ Bot starts without errors
- ✅ Live prices stream to console
- ✅ Telegram alerts work
- ✅ Paper trading runs without crashes for 1+ week
- ✅ You understand all 3 strategies
- ✅ You understand risk management rules
- ✅ You've reviewed logs without alarming errors

---

## 📋 Final Confirmation

```bash
# Run this once before going live:
python validate_setup.py && python main.py &
sleep 60
pkill -f "python main.py"

# If no errors: YOU'RE READY! 🚀
```

---

**Checklist Version**: 1.0  
**Last Updated**: Feb 23, 2026  
**Status**: Ready for production deployment

*Patient as a Monk. Aggressive as a Lion.* 🦁🙏
