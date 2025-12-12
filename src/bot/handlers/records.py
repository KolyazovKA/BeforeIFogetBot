from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from src.bot.states.record import RecordStates
from src.database.repositories.topic import TopicRepository
from src.database.repositories.record import RecordRepository
from src.database.repositories.user import UserRepository
from src.database.models import ReminderType
from datetime import datetime
import re

router = Router()

DATE_RE = re.compile(r"^\d{2}\.\d{2}\.\d{4}$")

@router.message(F.text == "➕ Добавить запись")
async def add_record_start(message: Message, state: FSMContext, db_session=None):
    topics = await TopicRepository(db_session).list_all()
    if not topics:
        await message.answer("Нет доступных тем. Обратитесь к администратору.")
        return
    kb = []
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    ikb = InlineKeyboardMarkup()
    for t in topics:
        ikb.add(InlineKeyboardButton(t.name, callback_data=f"add:topic:{t.id}"))
    await message.answer("Выберите тему:", reply_markup=ikb)
    await state.set_state(RecordStates.choosing_topic)

@router.callback_query(F.data.startswith("add:topic:"))
async def add_topic_chosen(cb: CallbackQuery, state: FSMContext, db_session=None):
    _, _, topic_id = cb.data.split(":")
    await state.update_data(topic_id=int(topic_id))
    await cb.message.answer("Введите текст записи (максимум 2000 символов):")
    await state.set_state(RecordStates.entering_content)
    await cb.answer()

@router.message(RecordStates.entering_content)
async def enter_content(message: Message, state: FSMContext):
    text = message.text.strip()
    if len(text) > 2000:
        await message.answer("Текст слишком длинный.")
        return
    await state.update_data(content=text)
    await message.answer("Введите срок в формате ДД.MM.ГГГГ или /skip")
    await state.set_state(RecordStates.entering_deadline)

@router.message(RecordStates.entering_deadline)
async def enter_deadline(message: Message, state: FSMContext):
    text = message.text.strip()
    if text.lower() == "/skip":
        await state.update_data(deadline=None)
    else:
        if not DATE_RE.match(text):
            await message.answer("Неверный формат даты. Используйте ДД.MM.ГГГГ или /skip")
            return
        try:
            dt = datetime.strptime(text, "%d.%m.%Y").date()
            await state.update_data(deadline=dt)
        except ValueError:
            await message.answer("Некорректная дата.")
            return
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    ikb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton("Только мне", callback_data="reminder:me")],
        [InlineKeyboardButton("Всем", callback_data="reminder:all")],
        [InlineKeyboardButton("Без напоминаний", callback_data="reminder:none")],
    ])
    await message.answer("Выберите тип напоминания:", reply_markup=ikb)
    await state.set_state(RecordStates.choosing_reminder)

@router.callback_query(F.data.startswith("reminder:"))
async def choose_reminder(cb: CallbackQuery, state: FSMContext, db_session=None):
    _, rtype = cb.data.split(":")
    await state.update_data(reminder_type=rtype)
    data = await state.get_data()
    # Create record
    user_repo = UserRepository(db_session)
    user = await user_repo.get_by_telegram_id(cb.from_user.id)
    rrepo = RecordRepository(db_session)
    reminder_enum = ReminderType(rtype)
    record = await rrepo.create(
        topic_id=int(data["topic_id"]),
        user_id=user.id if user else None,
        content=data["content"],
        deadline=data.get("deadline"),
        reminder_type=reminder_enum,
    )
    await cb.message.answer(f"Запись создана. ID: {record.id}")
    await state.clear()
    await cb.answer()
