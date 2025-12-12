from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.database.models import User

class UserRepository:
    """Repository for users table."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_telegram_id(self, telegram_id: int) -> User | None:
        q = select(User).where(User.telegram_id == telegram_id)
        res = await self.session.execute(q)
        return res.scalars().first()

    async def create_or_update(self, telegram_id: int, username: str | None, first_name: str | None, is_admin: bool = False) -> User:
        user = await self.get_by_telegram_id(telegram_id)
        if user:
            user.username = username
            user.first_name = first_name
            user.is_admin = is_admin or user.is_admin
            self.session.add(user)
            await self.session.commit()
            await self.session.refresh(user)
            return user
        user = User(telegram_id=telegram_id, username=username, first_name=first_name, is_admin=is_admin)
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user

