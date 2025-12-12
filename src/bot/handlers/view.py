from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from src.database.repositories.topic import TopicRepository
from src.database.repositories.record import RecordRepository
from src.bot.keyboards.pagination import pagination
from datetime import datetime

router = Router()

@router.message(F.text == "📋 Просмотр информации")
async def view_topics(message: Message, db_session=None):
    topics = await TopicRepository(db_session).list_all()
    if not topics:
        await message.answer("Темы отсутствуют.")
        return
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    ikb = InlineKeyboardMarkup()
    for t in topics:
        ikb.add(InlineKeyboardButton(t.name, callback_data=f"view:topic:{t.id}:page:1"))
    await message.answer("Выберите тему:", reply_markup=ikb)

@router.callback_query(F.data.startswith("view:topic:"))
async def view_topic_records(cb: CallbackQuery, db_session=None):
    parts = cb.data.split(":")
    # format: view:topic:{id}:page:{n}
    topic_id = int(parts[2])
    page = int(parts[4]) if len(parts) >= 5 else 1
    per_page = 3
    rrepo = RecordRepository(db_session)
    records = await rrepo.list_by_topic(topic_id)
    total = len(records)
    total_pages = max((total + per_page - 1) // per_page, 1)
    page = max(1, min(page, total_pages))
    start = (page - 1) * per_page
    chunk = records[start:start + per_page]
    text = ""
    for r in chunk:
        author = r.user.username if r.user else "unknown"
        dl = r.deadline.strftime("%d.%m.%Y") if r.deadline else "не указан"
        text += f"📌 Запись #{r.id}\n{r.content}\n📅 Срок: {dl}\n👤 Автор: @{author}\n🕒 Создано: {r.created_at}\n\n"
    await cb.message.answer(text or "Нет записей в теме.")
    kb = pagination(page, total_pages, prefix=f"view:topic:{topic_id}")
    await cb.message.answer("Навигация:", reply_markup=kb)
    await cb.answer()
