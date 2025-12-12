from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from src.database.models import Record, ReminderType
from datetime import date

class RecordRepository:
    """Repository for records."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, topic_id: int, user_id: int, content: str,
                     deadline: date | None, reminder_type: ReminderType) -> Record:
        r = Record(topic_id=topic_id, user_id=user_id, content=content,
                   deadline=deadline, reminder_type=reminder_type)
        self.session.add(r)
        await self.session.commit()
        await self.session.refresh(r)
        return r

    async def list_by_topic(self, topic_id: int, limit: int = 100) -> list[Record]:
        q = select(Record).where(Record.topic_id == topic_id).order_by(Record.created_at.desc()).limit(limit)
        res = await self.session.execute(q)
        return res.scalars().all()

    async def get(self, record_id: int) -> Record | None:
        q = select(Record).where(Record.id == record_id)
        res = await self.session.execute(q)
        return res.scalars().first()

    async def update(self, record: Record, **kwargs) -> Record:
        for k, v in kwargs.items():
            setattr(record, k, v)
        self.session.add(record)
        await self.session.commit()
        await self.session.refresh(record)
        return record

    async def due_for_reminder(self, target_date: date) -> list[Record]:
        q = select(Record).where(
            and_(Record.reminder_sent == False, Record.deadline == target_date)
        )
        res = await self.session.execute(q)
        return res.scalars().all()


