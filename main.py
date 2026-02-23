# ─────────────────────────────────────────
# LION_MONK Trading Bot
# main.py — Entry Point with Error Recovery
# Patient as a monk. Aggressive as a lion.
# ─────────────────────────────────────────

import time
import asyncio
import logging
from datetime import datetime

from core.broker import Broker
from core.data_feed import DataFeed
from core.telegram import TelegramAlerter
from core.error_handler import (
    retry_with_backoff,
    safe_call,
    broker_circuit_breaker,
    feed_circuit_breaker,
    RetryConfig,
)
from master.controller import MasterController
from config import Config

logging.basicConfig(
    level    = logging.INFO,
    format   = "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers = [
        logging.FileHandler("logs/errors.log"),
        logging.StreamHandler(),
    ]
)
logger = logging.getLogger(__name__)

# ── Constants ─────────────────────────────
NIFTY_TOKEN     = Config.NIFTY_TOKEN
EXCHANGE        = Config.EXCHANGE
CHECK_INTERVAL  = 60       # seconds between ticks
HISTORICAL_DAYS = 30
RECONNECT_ATTEMPTS = 3     # max reconnection tries
RECONNECT_DELAY = 10       # delay between reconnect attempts

# ── Market Hours (IST) ────────────────────
MARKET_OPEN  = (9, 15)
MARKET_CLOSE = (15, 25)

# ── Single persistent event loop ─────────
_loop = asyncio.new_event_loop()
asyncio.set_event_loop(_loop)

def run(coro):
    return _loop.run_until_complete(coro)


# ─────────────────────────────────────────
#  Market Hours Utility
# ─────────────────────────────────────────

def is_market_open() -> bool:
    now = datetime.now()
    if now.weekday() >= 5:
        return False
    t = (now.hour, now.minute)
    return MARKET_OPEN <= t <= MARKET_CLOSE


def wait_for_market():
    while not is_market_open():
        now = datetime.now()
        if now.weekday() >= 5:
            print(f"  📅 Weekend — market closed. Waiting...        ", end="\r")
        else:
            print(
                f"  ⏳ Market opens 09:15 IST | "
                f"Now: {now.strftime('%H:%M:%S')}  ",
                end="\r"
            )
        time.sleep(30)
    print("\n  ✅ Market is open — starting!\n")


# ─────────────────────────────────────────
#  Broker Connection with Retry
# ─────────────────────────────────────────

@retry_with_backoff(
    config=RetryConfig(max_retries=3, initial_delay=2.0),
    exception_types=(Exception,),
)
def login_broker(broker: Broker) -> bool:
    """Connect and login to broker with automatic retry."""
    try:
        if broker.login():
            logger.info("✅ Broker login successful")
            broker_circuit_breaker.record_success()
            return True
        else:
            logger.error("❌ Broker login failed — invalid credentials?")
            broker_circuit_breaker.record_failure()
            return False
    except Exception as e:
        logger.error(f"❌ Broker login error: {e}")
        broker_circuit_breaker.record_failure()
        raise


# ─────────────────────────────────────────
#  Data Feed Connection with Retry
# ─────────────────────────────────────────

@retry_with_backoff(
    config=RetryConfig(max_retries=2, initial_delay=1.0),
    exception_types=(Exception,),
)
def start_data_feed(feed: DataFeed) -> bool:
    """Start live data feed with automatic retry."""
    try:
        feed.start()
        logger.info("✅ Data feed started")
        feed_circuit_breaker.record_success()
        return True
    except Exception as e:
        logger.warning(f"⚠️  Data feed error: {e}")
        feed_circuit_breaker.record_failure()
        raise


# ─────────────────────────────────────────
    now = datetime.now()
    if now.weekday() >= 5:
        return False
    t = (now.hour, now.minute)
    return MARKET_OPEN <= t <= MARKET_CLOSE


def wait_for_market():
    while not is_market_open():
        now = datetime.now()
        if now.weekday() >= 5:
            print(f"  📅 Weekend — market closed. Waiting...        ", end="\r")
        else:
            print(
                f"  ⏳ Market opens 09:15 IST | "
                f"Now: {now.strftime('%H:%M:%S')}  ",
                end="\r"
            )
        time.sleep(30)
    print("\n  ✅ Market is open — starting!\n")


# ─────────────────────────────────────────
#  Main
# ─────────────────────────────────────────

def main():
    print("""
    ╔══════════════════════════════════╗
    ║      LION_MONK TRADING BOT       ║
    ║   Patient. Precise. Powerful.    ║
    ║   Hard earned money protected.   ║
    ╚══════════════════════════════════╝
    """)

    mode = "📝 PAPER TRADING" if Config.PAPER_TRADING else "💰 LIVE TRADING"
    print(f"  Mode: {mode}\n")

    broker = None
    feed = None
    alerter = None
    master = None

    try:
        # ── Step 1: Connect Broker ────────────
        print("🔗 Connecting to broker...")
        broker = Broker()
        
        try:
            login_broker(broker)
        except Exception as e:
            logger.error(f"❌ Cannot start — broker login failed: {e}")
            return

        # ── Step 2: Start Live Feed ───────────
        print("📡 Starting live data feed...")
        feed = DataFeed(broker.get_api())
        
        try:
            start_data_feed(feed)
        except Exception as e:
            logger.warning(f"⚠️  Data feed failed to start: {e}")
            logger.warning("⚠️  Continuing without live ticks (signals may be delayed)")
            feed = None
        
        time.sleep(2)   # wait for feed to connect

        # ── Step 3: Setup Telegram ────────────
        print("📱 Setting up Telegram alerts...")
        alerter = TelegramAlerter()
        
        try:
            run(alerter.send_status(
                f"LION\\_MONK online 🦁 | {mode}", "SUCCESS"
            ))
        except Exception as e:
            logger.warning(f"⚠️  Telegram setup failed: {e}")
            logger.warning("⚠️  Continuing without alerts")

        # ── Step 4: Load Historical Data ──────
        print("📐 Loading historical data...")
        try:
            historical_df = broker.get_historical(
                symbol   = NIFTY_TOKEN,
                exchange = EXCHANGE,
                days     = HISTORICAL_DAYS,
            )
        except Exception as e:
            logger.warning(f"⚠️  Historical data fetch failed: {e}")
            logger.warning("⚠️  S/R and SMC engines will be limited")
            historical_df = None

        if historical_df is None or historical_df.empty:
            print("⚠️  No historical data — proceeding with caution")
            try:
                run(alerter.send_status(
                    "⚠️ Historical data failed", "WARNING"
                ))
            except:
                pass
        else:
            print(f"✅ {len(historical_df)} candles loaded\n")

        # ── Step 5: Initialize Master Controller ──
        print("🧠 Initializing master controller...")
        master = MasterController(
            api           = broker.get_api() if not Config.PAPER_TRADING else None,
            alerter       = alerter,
            historical_df = historical_df if historical_df is not None else None,
        )

        # ── Step 6: Morning Setup ─────────────
        print("📋 Running morning setup...")
        try:
            master.morning_setup()
        except Exception as e:
            logger.error(f"❌ Morning setup failed: {e}")
            raise

        # ── Step 7: Wait for Market ───────────
        print("⏳ Checking market hours...")
        wait_for_market()

        # ── Step 8: Trading Loop ──────────────
        print("🦁 LION_MONK is running...")
        print("   Press Ctrl+C to stop\n")

        market_was_open = True
        last_feed_check = time.time()
        feed_check_interval = 60  # Check feed health every minute

        try:
            while True:

                now = datetime.now()

                # ── Market closed ─────────────
                if not is_market_open():
                    if market_was_open:
                        # Just closed — run EOD
                        print("\n🔔 Market closed — running end of day...")
                        try:
                            master.end_of_day()
                        except Exception as e:
                            logger.error(f"⚠️  End-of-day failed: {e}")
                        market_was_open = False

                    # Weekend or after hours — sleep longer
                    if now.weekday() >= 5:
                        time.sleep(300)   # 5 min
                    else:
                        time.sleep(60)
                    continue

                # ── Market open ───────────────
                if not market_was_open:
                    # New day — morning setup again
                    print("\n🌅 New day — running morning setup...")
                    try:
                        master.morning_setup()
                    except Exception as e:
                        logger.error(f"⚠️  Morning setup failed: {e}")
                    market_was_open = True

                # ── Check feed health ─────────
                if time.time() - last_feed_check > feed_check_interval:
                    if feed is not None:
                        try:
                            if not feed_circuit_breaker.can_execute():
                                logger.warning("⚠️  Data feed circuit breaker OPEN")
                                # Try to restart feed
                                try:
                                    start_data_feed(feed)
                                except:
                                    pass
                        except Exception as e:
                            logger.warning(f"⚠️  Feed health check error: {e}")
                    last_feed_check = time.time()

                # ── Get live price ────────────
                live_price = None
                if feed is not None:
                    try:
                        live_price = feed.get_price(NIFTY_TOKEN)
                    except Exception as e:
                        logger.warning(f"⚠️  Failed to get live price: {e}")

                if not live_price or live_price <= 0:
                    print(
                        f"  ⏳ Waiting for price feed...  "
                        f"{now.strftime('%H:%M:%S')}",
                        end="\r"
                    )
                    time.sleep(5)
                    continue

                # ── Status line ───────────────
                print(
                    f"  💹 Nifty: {live_price:.2f} | "
                    f"P&L: ₹{master.risk.daily_pnl:+,.0f} | "
                    f"Trades: {master.risk.trades_today} | "
                    f"Open: {len(master.open_positions)}   ",
                    end="\r"
                )

                # ── Tick ──────────────────────
                try:
                    master.tick(
                        current_price  = live_price,
                        current_volume = 0.0,   # volume from tick feed if available
                    )
                except Exception as e:
                    logger.error(f"❌ Tick processing error: {e}")
                    # Continue on error, don't break the loop

                time.sleep(CHECK_INTERVAL)

        except KeyboardInterrupt:
            print("\n\n⛔ LION_MONK stopping gracefully...")

            # EOD close if market was open
            if market_was_open and is_market_open():
                try:
                    master.end_of_day()
                except Exception as e:
                    logger.error(f"⚠️  End-of-day error during shutdown: {e}")

            # Send offline alert
            if alerter is not None:
                try:
                    run(alerter.send_status(
                        f"LION\\_MONK offline 🙏 | "
                        f"P&L: ₹{master.risk.daily_pnl:+,.0f}",
                        "WARNING"
                    ))
                except:
                    pass

            print("\n  Hard earned money — protected. 🙏\n")

    except Exception as e:
        logger.error(f"💥 Fatal error: {e}", exc_info=True)
        
        # Try to send error alert
        if alerter is not None:
            try:
                run(alerter.send_status(
                    f"💥 LION\\_MONK crashed: {str(e)[:100]}",
                    "ERROR"
                ))
            except:
                pass
        
        print(f"\n❌ Fatal error: {e}")
        print("   Check logs/errors.log for details\n")
        return 1

    finally:
        # Cleanup
        try:
            if alerter is not None:
                run(alerter.close())
        except:
            pass
        
        try:
            _loop.close()
        except:
            pass

    return 0


if __name__ == "__main__":
    main()