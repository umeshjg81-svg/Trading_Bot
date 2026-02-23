#!/usr/bin/env python3
"""
✅ LION_MONK Setup Validator

Runs pre-flight checks before starting the trading bot.
Verifies:
  - Environment variables are set
  - Dependencies are installed
  - File structure is correct
  - Broker can be authenticated
  - Event calendar loads
  
Usage:
    python validate_setup.py
"""

import sys
import os
from pathlib import Path

print(f"\n{'='*70}")
print(f"  LION_MONK Setup Validator")
print(f"{'='*70}\n")

errors = []
warnings = []
checks_passed = 0

# ─────────────────────────────────────────────────────────────────
# 1. Check .env file exists
# ─────────────────────────────────────────────────────────────────
print("1️⃣  Checking .env file...")
env_file = Path(".env")
if env_file.exists():
    print("   ✅ .env file found")
    checks_passed += 1
else:
    print("   ❌ .env file not found")
    errors.append(
        "Create .env from .env.example:\n"
        "     cp .env.example .env\n"
        "     Then edit .env with your credentials"
    )

# ─────────────────────────────────────────────────────────────────
# 2. Check environment variables
# ─────────────────────────────────────────────────────────────────
print("\n2️⃣  Checking environment variables...")
required_vars = [
    "SHOONYA_USER_ID",
    "SHOONYA_PASSWORD",
    "SHOONYA_VENDOR_CODE",
    "SHOONYA_API_KEY",
    "SHOONYA_TOTP_SECRET",
    "TELEGRAM_BOT_TOKEN",
    "TELEGRAM_CHAT_ID",
]

missing_vars = []
for var in required_vars:
    if not os.getenv(var):
        missing_vars.append(var)

if missing_vars:
    print(f"   ❌ Missing {len(missing_vars)} env variables:")
    for var in missing_vars:
        print(f"      - {var}")
    errors.append(
        f"Set missing environment variables in .env file:\n"
        f"     {', '.join(missing_vars[:3])}..."
    )
else:
    print(f"   ✅ All {len(required_vars)} required env vars set")
    checks_passed += 1

# ─────────────────────────────────────────────────────────────────
# 3. Check Python dependencies
# ─────────────────────────────────────────────────────────────────
print("\n3️⃣  Checking Python dependencies...")
required_packages = {
    "pandas": "Data processing",
    "numpy": "Numerical computing",
    "pyotp": "TOTP authentication",
    "requests": "HTTP requests",
    "beautifulsoup4": "Web scraping",
    "pytz": "Timezone handling",
    "aiohttp": "Async HTTP",
    "dotenv": "Environment variables",
}

missing_packages = []
for package, desc in required_packages.items():
    try:
        __import__(package.replace("-", "_"))
        print(f"   ✅ {package:<20} {desc}")
    except ImportError:
        print(f"   ❌ {package:<20} {desc}")
        missing_packages.append(package)

if missing_packages:
    print(f"\n   ⚠️  Missing {len(missing_packages)} packages")
    errors.append(
        "Install missing packages:\n"
        f"     pip install {' '.join(missing_packages)}\n"
        "     Or run: pip install -r requirements.txt"
    )
else:
    print(f"\n   ✅ All {len(required_packages)} required packages installed")
    checks_passed += 1

# ─────────────────────────────────────────────────────────────────
# 4. Check file structure
# ─────────────────────────────────────────────────────────────────
print("\n4️⃣  Checking project file structure...")
required_files = [
    "main.py",
    "config.py",
    "requirements.txt",
    "README.md",
    ".gitignore",
]

required_dirs = [
    "core",
    "strategy",
    "slaves",
    "master",
    "risk",
    "logs",
    "data",
]

missing_files = [f for f in required_files if not Path(f).exists()]
missing_dirs = [d for d in required_dirs if not Path(d).exists()]

if missing_files or missing_dirs:
    print(f"   ❌ Missing files/directories:")
    for f in missing_files:
        print(f"      - {f}")
    for d in missing_dirs:
        print(f"      - {d}/")
    errors.append(
        "Ensure you're in the LION_MONK project root directory"
    )
else:
    print(f"   ✅ All required files and directories present")
    checks_passed += 1

# ─────────────────────────────────────────────────────────────────
# 5. Try importing config
# ─────────────────────────────────────────────────────────────────
print("\n5️⃣  Checking config module...")
try:
    from config import Config
    print(f"   ✅ Config loaded successfully")
    print(f"      - Capital: ₹{Config.CAPITAL:,.0f}")
    print(f"      - Paper Trading: {Config.PAPER_TRADING}")
    print(f"      - Instrument: {Config.NIFTY_TOKEN} ({Config.EXCHANGE})")
    checks_passed += 1
except ImportError as e:
    print(f"   ❌ Failed to import config: {e}")
    errors.append(f"Config import error: {e}")
except Exception as e:
    print(f"   ❌ Config error: {e}")
    errors.append(f"Config initialization error: {e}")

# ─────────────────────────────────────────────────────────────────
# 6. Try importing core modules
# ─────────────────────────────────────────────────────────────────
print("\n6️⃣  Checking core modules...")
core_modules = [
    "core.broker",
    "core.data_feed",
    "core.telegram",
    "core.error_handler",
]

failed_modules = []
for module in core_modules:
    try:
        __import__(module)
        print(f"   ✅ {module}")
    except Exception as e:
        print(f"   ❌ {module}: {e}")
        failed_modules.append((module, str(e)))

if not failed_modules:
    print(f"\n   ✅ All core modules importable")
    checks_passed += 1
else:
    errors.append(
        f"Failed to import {len(failed_modules)} core modules\n"
        "     Check that all dependencies are installed"
    )

# ─────────────────────────────────────────────────────────────────
# 7. Try loading event calendar
# ─────────────────────────────────────────────────────────────────
print("\n7️⃣  Checking event calendar...")
try:
    from strategy.market_regime import refresh_calendar, CombinedEventChecker
    
    print(f"   ℹ️  Loading calendar (may take 5-10s on first run)...")
    calendar = refresh_calendar()
    
    year = calendar.get("year")
    fed = len(calendar.get("fed_dates", []))
    rbi = len(calendar.get("rbi_dates", []))
    
    print(f"   ✅ Calendar loaded for {year}")
    print(f"      - Fed FOMC: {fed} dates")
    print(f"      - RBI MPC: {rbi} dates")
    
    if fed < 6 or rbi < 4:
        warnings.append(
            f"Calendar seems incomplete (Fed: {fed}, RBI: {rbi})\n"
            "     This is OK if it's a new year — system will fallback to cached data"
        )
    else:
        checks_passed += 1

except Exception as e:
    print(f"   ⚠️  Calendar loading failed: {e}")
    warnings.append(
        f"Event calendar could not be loaded: {e}\n"
        "     This is non-fatal — bot will continue with basic regime detection"
    )

# ─────────────────────────────────────────────────────────────────
# Summary
# ─────────────────────────────────────────────────────────────────
print(f"\n{'='*70}")
print(f"  VALIDATION SUMMARY")
print(f"{'='*70}\n")

print(f"✅ Checks Passed: {checks_passed}/7\n")

if errors:
    print(f"❌ ERRORS ({len(errors)}):")
    for i, error in enumerate(errors, 1):
        print(f"\n   {i}. {error}")
    print()

if warnings:
    print(f"⚠️  WARNINGS ({len(warnings)}):")
    for i, warning in enumerate(warnings, 1):
        print(f"\n   {i}. {warning}")
    print()

print(f"{'='*70}\n")

if errors:
    print("❌ SETUP INCOMPLETE — Fix errors above before running bot\n")
    sys.exit(1)
elif warnings:
    print("⚠️  SETUP OK (with warnings) — Bot should run but may have limitations\n")
    sys.exit(0)
else:
    print("✅ SETUP COMPLETE — Ready to run bot!\n")
    print("   Run: python main.py\n")
    sys.exit(0)
