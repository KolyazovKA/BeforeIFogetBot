from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.database.models import Topic

class TopicRepository:
    """Repository for topics."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_all(self) -> list[Topic]:
        q = select(Topic).order_by(Topic.name)
        res = await self.session.execute(q)
        return res.scalars().all()

    async def create(self, name: str, created_by: int | None) -> Topic:
        topic = Topic(name=name, created_by=created_by)
        self.session.add(topic)
        await self.session.commit()
        await self.session.refresh(topic)
        return topic

    async def get(self, topic_id: int) -> Topic | None:
        q = select(Topic).where(Topic.id == topic_id)
        res = await self.session.execute(q)
        return res.scalars().first()

    async def get_by_name(self, name: str) -> Topic | None:
        q = select(Topic).where(Topic.name == name)
        res = await self.session.execute(q)
        return res.scalars().first()

    async def update(self, topic: Topic, new_name: str) -> Topic:
        topic.name = new_name
        self.session.add(topic)
        await self.session.commit()
        await self.session.refresh(topic)
        return topic

    async def delete(self, topic: Topic) -> None:
        await self.session.delete(topic)
        await self.session.commit()

