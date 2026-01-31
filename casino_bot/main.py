"""
Casino Bot - Main Entry Point
Production-grade Telegram Casino with SaaS licensing, RBAC, and persistence
"""

import asyncio
import logging
import sys
from datetime import datetime

from aiogram import Dispatcher, Bot, F
from aiogram.types import BotCommand, BotCommandScopeDefault
from aiogram.fsm.storage.memory import MemoryStorage

from config import Config, Texts
from database import db
from middlewares import LicenseMiddleware, RateLimitMiddleware, BanCheckMiddleware
from handlers import (
    start_router,
    games_menu_router,
    games_play_router,
    admin_router
)

# ============== LOGGING ==============
logging.basicConfig(
    level=logging.INFO if not Config.DEBUG else logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('casino_bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


# ============== SETUP ==============
async def setup_bot_commands(bot: Bot):
    """Setup default bot commands"""
    commands = [
        BotCommand(command="start", description="🎰 Начать играть"),
        BotCommand(command="menu", description="📋 Главное меню"),
        BotCommand(command="admin", description="🔐 Админ панель"),
        BotCommand(command="help", description="❓ Помощь"),
    ]
    await bot.set_my_commands(commands, BotCommandScopeDefault())
    logger.info("Bot commands set successfully")


async def on_startup(dp: Dispatcher, bot: Bot):
    """Run on bot startup"""
    logger.info("=" * 50)
    logger.info("🎰 Casino Bot Starting...")
    logger.info(f"Bot Token: {Config.BOT_TOKEN[:20]}...")
    logger.info(f"Owner ID: {Config.OWNER_ID}")
    logger.info(f"Database: {Config.DB_PATH}")
    logger.info(f"License Expiry: {Config.LICENSE_EXPIRY_DATE.strftime('%Y-%m-%d')}")
    logger.info("=" * 50)

    # Initialize database
    await db.init_db()
    logger.info("✅ Database initialized")

    # Setup commands
    await setup_bot_commands(bot)

    # Send startup notification to owner
    try:
        await bot.send_message(
            Config.OWNER_ID,
            "🎰 <b>Casino Bot Started!</b>\n\n"
            f"⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"📍 Database: {Config.DB_PATH}\n"
            f"🔑 License Valid Until: {Config.LICENSE_EXPIRY_DATE.strftime('%Y-%m-%d')}\n\n"
            "✅ Bot is ready to accept players!",
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"Failed to send startup notification: {e}")


async def on_shutdown(bot: Bot):
    """Run on bot shutdown"""
    logger.info("🎰 Casino Bot Shutting Down...")
    logger.info("💾 Saving data to database...")
    # Database will auto-commit on close
    logger.info("✅ Bot shutdown complete")


def register_handlers(dp: Dispatcher):
    """Register all handlers and routers"""
    # Register routers
    dp.include_router(start_router)
    dp.include_router(games_menu_router)
    dp.include_router(games_play_router)
    dp.include_router(admin_router)

    logger.info("✅ Handlers registered")


def register_middlewares(dp: Dispatcher):
    """Register middlewares"""
    # License middleware (checks expiry first)
    dp.message.middleware(LicenseMiddleware())
    dp.callback_query.middleware(LicenseMiddleware())

    # Rate limiting
    dp.message.middleware(RateLimitMiddleware(rate_limit_sec=0.5))
    dp.callback_query.middleware(RateLimitMiddleware(rate_limit_sec=0.3))

    # Ban check
    dp.message.middleware(BanCheckMiddleware())
    dp.callback_query.middleware(BanCheckMiddleware())

    logger.info("✅ Middlewares registered")


async def main():
    """Main bot function"""
    # Check license
    if datetime.now() > Config.LICENSE_EXPIRY_DATE:
        logger.error("❌ LICENSE EXPIRED!")
        logger.error(f"Expiry date was: {Config.LICENSE_EXPIRY_DATE.strftime('%Y-%m-%d')}")
        logger.error("Contact developer to renew license")
        return

    # Initialize bot and dispatcher
    bot = Bot(
        token=Config.BOT_TOKEN,
        parse_mode="HTML"
    )

    # Use memory storage (FSM states)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Startup
    await on_startup(dp, bot)

    # Register components
    register_handlers(dp)
    register_middlewares(dp)

    # Start polling
    logger.info("🚀 Starting bot polling...")
    try:
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        logger.info("Received KeyboardInterrupt")
    finally:
        await on_shutdown(bot)
        await bot.session.close()


if __name__ == "__main__":
    try:
        # Check config
        if not Config.BOT_TOKEN:
            logger.error("❌ BOT_TOKEN not set in .env file!")
            sys.exit(1)

        if not Config.OWNER_ID:
            logger.error("❌ OWNER_ID not set in .env file!")
            sys.exit(1)

        # Run bot
        asyncio.run(main())

    except Exception as e:
        logger.error(f"❌ Fatal error: {e}", exc_info=True)
        sys.exit(1)
