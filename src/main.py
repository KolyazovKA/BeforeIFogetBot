from asyncio import gather
import logging
import asyncio
from aiogram import Bot
from aiogram import Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram import types
from aiogram.dispatcher.router import Router
from src.config import Settings
from src.database.engine import engine, async_session_maker
from src.bot.middlewares.db import DBSessionMiddleware
from src.bot.handlers import start, menu, records, topics, view
from src.services.reminders import RemindersService
from sqlalchemy.ext.asyncio import AsyncEngine
from logging.config import dictConfig

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"default": {"format": "%(levelname)s:%(name)s:%(message)s"}},
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "default"}},
    "root": {"level": "INFO", "handlers": ["console"]},
}

dictConfig(LOGGING)
logger = logging.getLogger(__name__)

async def apply_migrations() -> None:
    """Apply alembic migrations on startup if possible."""
    import subprocess
    try:
        subprocess.run(["alembic", "upgrade", "head"], check=True)
        logger.info("Migrations applied")
    except Exception as e:
        logger.error("Failed to apply migrations: %s", e)

async def main() -> None:
    settings = Settings()
    bot = Bot(token=settings.BOT_TOKEN, parse_mode=types.ParseMode.HTML)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    # Middlewares
    dp.message.middleware(DBSessionMiddleware(async_session_maker))
    dp.callback_query.middleware(DBSessionMiddleware(async_session_maker))

    # Register routers
    dp.include_router(start.router)
    dp.include_router(menu.router)
    dp.include_router(records.router)
    dp.include_router(topics.router)
    dp.include_router(view.router)

    # Start background reminder service
    reminders = RemindersService(bot=bot, session_maker=async_session_maker)
    await apply_migrations()
    await reminders.start()

    try:
        logger.info("Starting polling")
        await dp.start_polling(bot)
    finally:
        logger.info("Shutting down")
        await reminders.shutdown()
        await bot.session.close()
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(main())

