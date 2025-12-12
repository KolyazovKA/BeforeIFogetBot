from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from aiogram.dispatcher.handler import CancelHandler, HandlerObject
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

class DBSessionMiddleware(BaseMiddleware):
    """Middleware which attaches an AsyncSession to the context of handlers."""

    def __init__(self, session_maker: async_sessionmaker):
        super().__init__()
        self.session_maker = session_maker

    async def __call__(self, handler: HandlerObject, event: TelegramObject, data: dict):
        async with self.session_maker() as session:
            data["db_session"] = session  # available in handlers via dependency
            try:
                return await handler(event, data)
            finally:
                await session.rollback()

