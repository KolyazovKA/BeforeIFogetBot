from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy.ext.asyncio import async_sessionmaker
from datetime import datetime, timedelta, date
from aiogram import Bot
from src.database.repositories.record import RecordRepository
from src.database.repositories.user import UserRepository
from src.database.repositories.topic import TopicRepository
import logging

logger = logging.getLogger(__name__)

class RemindersService:
    """
    Служба, проверяющая записи и отправляющая напоминания.
    Запуск: start() — запускает APScheduler.
    """
    def __init__(self, bot: Bot, session_maker: async_sessionmaker):
        self.bot = bot
        self.session_maker = session_maker
        self.scheduler = AsyncIOScheduler(timezone="UTC")

    async def _check_and_send(self):
        """Проверить записи и отправить напоминания за 1 день."""
        target = date.today() + timedelta(days=1)
        async with self.session_maker() as session:
            repo = RecordRepository(session)
            records = await repo.due_for_reminder(target)
            if not records:
                return
            user_repo = UserRepository(session)
            topic_repo = TopicRepository(session)
            for r in records:
                try:
                    topic = await topic_repo.get(r.topic_id)
                    users_to_send = []
                    if r.reminder_type.name == "ME":
                        if r.user and r.user.telegram_id:
                            users_to_send = [r.user.telegram_id]
                    elif r.reminder_type.name == "ALL":
                        # all users
                        all_users = await session.execute("SELECT telegram_id FROM users")
                        users_to_send = [row[0] for row in all_users.fetchall()]
                    if not users_to_send:
                        await repo.mark_sent(r)
                        continue
                    text = (
                        "⏰ Напоминание о сроке!\n\n"
                        f"Тема: {topic.name}\n"
                        f"Информация: {r.content}\n"
                        f"📅 Срок: {r.deadline.strftime('%d.%m.%Y')} (завтра!)"
                    )
                    for tg in users_to_send:
                        try:
                            await self.bot.send_message(chat_id=tg, text=text)
                        except Exception as e:
                            logger.warning("Failed to send reminder to %s: %s", tg, e)
                    await repo.mark_sent(r)
                except Exception as e:
                    logger.exception("Failed to process reminder for record %s: %s", r.id, e)

    async def start(self):
        # проверять каждый час
        self.scheduler.add_job(self._check_and_send, CronTrigger(minute=0))
        self.scheduler.start()

    async def shutdown(self):
        self.scheduler.shutdown(wait=False)
