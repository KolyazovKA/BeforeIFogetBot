from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from src.bot.states.topic import TopicStates
from src.database.repositories.topic import TopicRepository
from src.database.repositories.user import UserRepository

router = Router()

@router.message(F.text == "📁 Управление темами")
async def manage_topics(message: Message, db_session=None):
    # check admin
    user_repo = UserRepository(db_session)
    user = await user_repo.get_by_telegram_id(message.from_user.id)
    if not user or not user.is_admin:
        await message.answer("Только администратор может управлять темами.")
        return
    await message.answer("Выберите действие:", reply_markup=None)
    await message.answer("/add_topic — добавить тему\n/edit_topic — редактировать тему\n/delete_topic — удалить тему")

@router.message(commands=["add_topic"])
async def add_topic_start(message: Message, state: TopicStates, db_session=None):
    await state.set_state(TopicStates.entering_name)
    await message.answer("Введите название новой темы или /cancel")

@router.message(TopicStates.entering_name)
async def add_topic_finish(message: Message, state: TopicStates, db_session=None):
    repo = TopicRepository(db_session)
    name = message.text.strip()
    if not name:
        await message.answer("Название не может быть пустым.")
        return
    exists = await repo.get_by_name(name)
    if exists:
        await message.answer("Тема с таким именем уже существует.")
        await state.clear()
        return
    # created_by set to current user id if exists
    user_repo = UserRepository(db_session)
    user = await user_repo.get_by_telegram_id(message.from_user.id)
    created_by = user.id if user else None
    await repo.create(name=name, created_by=created_by)
    await message.answer(f"Тема '{name}' создана.")
    await state.clear()

# /edit_topic and /delete_topic handlers would be similar — omitted for brevity but should follow same patterns
