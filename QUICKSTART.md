# 🦁 LION_MONK Quick Reference

**TL;DR - Get started in 3 steps:**

```bash
# 1. Setup credentials (5 min)
cp .env.example .env
code .env          # Fill in your credentials

# 2. Install & validate (10 min)
pip install -r requirements.txt
python validate_setup.py

# 3. Run the bot! (30 min + as long as you want)
python main.py
```

---

## 📂 File Guide

| File | Purpose | When to Use |
|------|---------|------------|
| **README.md** | Full documentation | First time setup, questions |
| **SETUP.md** | Configuration explained | Understanding what changed |
| **CHECKLIST.md** | Step-by-step guide | Following setup process |
| **validate_setup.py** | Verify everything works | Before running bot |
| **.env.example** | Credentials template | Copy to .env, fill in values |
| **.env** | Your actual credentials | Never commit, keep local |

---

## 🚀 Quick Commands

```bash
# Setup
cp .env.example .env              # Create credentials file
pip install -r requirements.txt   # Install dependencies
python validate_setup.py          # Verify everything

# Run
python main.py                    # Start the bot

# Monitor
tail -f logs/errors.log          # Watch errors
tail -f logs/trades.log          # Watch trades
tail -f logs/signals.log         # Watch signals

# Debug
LOG_LEVEL=DEBUG python main.py   # Verbose output
python -c "from config import Config; print(Config.CAPITAL)"  # Check config
```

---

## 🎯 Market Hours (IST)

| Time | Status |
|------|--------|
| 09:15 - 15:25 | 🟢 Market Open (Weekdays) |
| 15:25 - 09:15 | 🔴 Market Closed |
| Saturday-Sunday | 🔴 Weekend (No trading) |

Bot waits for 09:15, closes all positions before 15:25, stops on weekends.

---

## 💰 Position Sizing

| Grade | Risk | Example (₹10k capital) |
|-------|------|----------------------|
| **A+** | 10% | ₹1000 max risk |
| **A** | 5% | ₹500 max risk |
| **B** | 2% | ₹200 max risk |
| **C** | 0% | No trade |

Stop-loss determines quantity: `Qty = Risk ÷ (Entry - Stop)`

---

## 📊 Daily Loss Limit

```
Daily P&L = All trades closed today
Limit     = -8% of ₹10,000 = -₹800

If Daily P&L < -₹800 → Bot stops accepting new signals
            → Waits until next day
```

---

## 🔒 Security Checklist

```bash
✅ Before ANYTHING:
   cp .env.example .env
   # Edit .env with your credentials
   # NEVER commit .env to git

✅ Verify:
   git status | grep .env
   # Should NOT show .env
   # Should show .env.example only

✅ Always:
   PAPER_TRADING=True    # First 2+ weeks
   CAPITAL=1000         # Start small
```

---

## 🐛 Common Issues

| Problem | Fix |
|---------|-----|
| `ModuleNotFoundError` | `pip install -r requirements.txt` |
| Broker login fails | Check `.env` (user ID, password, API key) |
| No live prices | Check internet; restart bot |
| Validation fails | Run `python validate_setup.py` to diagnose |
| Telegram not alerting | Check bot token and chat ID in `.env` |

---

## 📈 Key Files to Monitor

```bash
logs/errors.log    # 🔴 Problems go here - check daily
logs/signals.log   # 🟡 Signals generated - understand strategy
logs/trades.log    # 🟢 Filled orders - verify execution
```

---

## 🌐 Information Sources

- **Documentation**: [README.md](README.md)
- **Setup Help**: [SETUP.md](SETUP.md)
- **Step-by-step**: [CHECKLIST.md](CHECKLIST.md)
- **Broker API**: NorenRestApiPy docs
- **Market Calendar**: Fed + RBI official sites (Jan each year)

---

## ⚡ Keyboard Shortcuts

| Action | Command |
|--------|---------|
| Start bot | `python main.py` |
| Stop bot | `Ctrl+C` (graceful shutdown) |
| Force stop | `Ctrl+C Ctrl+C` (immediate exit) |
| Kill stuck process | `pkill -f "python main.py"` |

---

## 📱 Telegram Alerts

Bot sends alerts for:
- ✅ **Trade Entry**: When signal is executed
- 🎯 **Target Hit**: When profit target reached
- 🛑 **SL Hit**: When stop-loss triggered
- 📊 **Daily Summary**: End of market hours
- ⚠️ **Errors**: If something breaks

**Check phone during market hours 09:15-15:25 IST!**

---

## 🎓 Strategy Quick Reference

### 1. **SMC** (Smart Money Concepts)
- Finds institutional order clusters
- Looks for Order Blocks & Fair Value Gaps
- Best in: Trending markets

### 2. **ORB** (Open Range Breakout)
- Trades first hour volatility (09:15-10:15)
- Breakout above/below first-hour range
- Best in: High volatility mornings

### 3. **S/R** (Support/Resistance)
- Identifies price bounce levels
- Multiple touches = strong level
- Best in: Range-bound markets

**Signal generated when 2+ strategies agree** (confluence = stronger signals)

---

## 🏦 Capital Management

```
Starting Capital:     ₹10,000
Paper Mode Duration:  2-4 weeks (CRITICAL!)
First Live Capital:   ₹1,000-2,000 (NOT your full stack)

Growth Path:
  Month 1: ₹1,000 + profits
  Month 2: ₹2,000 + profits
  Month 3: ₹5,000 + profits
  Month 4: Full capital (if profitable)
```

---

## ✅ Before Going Live

- [ ] Paper trading 2+ weeks, no crashes
- [ ] Understand all 3 strategies
- [ ] Understand risk management
- [ ] Read [README.md](README.md) completely
- [ ] Verified all logs look good
- [ ] Telegram alerts working
- [ ] Broker account has funds
- [ ] Capital set to small amount (₹1k-2k)

---

## 🆘 Emergency Procedures

**Bot acting weird?**
```bash
# 1. Stop it
Ctrl+C

# 2. Check logs
tail -50 logs/errors.log

# 3. Validate setup
python validate_setup.py

# 4. Restart
python main.py
```

**Stuck in a trade?**
```bash
# Emergency manual close (if needed):
# Use broker dashboard, close via browser
# Only use if bot is completely unresponsive
```

**API/Network issues?**
```bash
# System will auto-retry, circuit breaker will protect
# Just keep bot running, it recovers automatically
# Check logs after market close
```

---

## 📞 Need Help?

1. **Check logs** → `tail -f logs/errors.log`
2. **Run validator** → `python validate_setup.py`
3. **Read docs** → [README.md](README.md), [SETUP.md](SETUP.md)
4. **Google error** → Copy error message into search
5. **Enable debug** → `LOG_LEVEL=DEBUG python main.py`

---

## 📋 Setup Progress Tracker

Track your progress:

- [ ] Read this Quick Reference (5 min)
- [ ] Copy .env.example → .env (2 min)
- [ ] Edit .env with credentials (5 min)
- [ ] Run `pip install -r requirements.txt` (5 min)
- [ ] Run `python validate_setup.py` (2 min)
- [ ] Read [README.md](README.md) (30 min)
- [ ] Run paper trading for 1 hour (60 min)
- [ ] Monitor logs without errors (ongoing)
- [ ] Reduce capital & enable live mode (5 min)
- [ ] First live trade day—monitor closely! (ongoing)
- [ ] Review daily results (10 min, every day)

**Total time to go live: ~2 hours + 2 weeks paper trading**

---

**Status**: ✅ Ready to Deploy

**Version**: 1.0 (Feb 23, 2026)

**Remember**: 
> *Start small. Test thoroughly. Grow slowly.*
> 
> *Patient as a Monk. Aggressive as a Lion.* 🦁🙏

---

## Next Steps

👉 **Right now**: Run `python validate_setup.py`

👉 **Then**: Create `.env` file and add credentials

👉 **Next**: Run `python main.py` for first time (paper mode)

👉 **Finally**: Read [CHECKLIST.md](CHECKLIST.md) for full setup!
