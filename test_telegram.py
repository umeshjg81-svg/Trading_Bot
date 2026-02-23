#!/usr/bin/env python3
"""Test Telegram connection"""

import asyncio
from core.telegram import TelegramBot
from config import Config

async def main():
    bot = TelegramBot(Config.TELEGRAM_BOT_TOKEN, Config.TELEGRAM_CHAT_ID)
    await bot.send_message('✅ LION_MONK is ready! 🦁\n\nTelegram notifications are now active.')
    print("✅ Telegram test message sent!")

if __name__ == "__main__":
    asyncio.run(main())
