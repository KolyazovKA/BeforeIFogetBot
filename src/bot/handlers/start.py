from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from src.bot.keyboards.menu import main_menu
from src.bot.handlers.start import router  # placeholder to avoid circular import
from src.config import Settings
from src.database.repositories.user import UserRepository

router = Router()

@router.message(commands=["start"])
async def cmd_start(message: Message, state: FSMContext, db_session=None):
    """
    /start — предлагает выбор роли; если админ — запрос пароля.
    """
    await state.clear()
    kb = None
    # Check if user exists
    repo = UserRepository(db_session)
    user = await repo.get_by_telegram_id(message.from_user.id)
    if user:
        # Show menu according to role
        markup = main_menu(user.is_admin)
        await message.answer("Главное меню:", reply_markup=markup)
        return
    # New user: ask role
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("Администратор", callback_data="role:admin"),
        InlineKeyboardButton("Обычный пользователь", callback_data="role:user"),
    )
    await message.answer("Выберите роль:", reply_markup=kb)

@router.callback_query(F.data.startswith("role:"))
async def choose_role(cb: CallbackQuery, state: FSMContext, db_session=None):
    _, role = cb.data.split(":", 1)
    await state.update_data(chosen_role=role)
    if role == "admin":
        await cb.message.answer("Введите пароль администратора:")
        from aiogram.fsm.state import State
        # set a transient state to expect password
        await state.set_state("awaiting_admin_password")
    else:
        # create user as normal
        repo = UserRepository(db_session)
        await repo.create_or_update(
            telegram_id=cb.from_user.id,
            username=cb.from_user.username,
            first_name=cb.from_user.first_name,
            is_admin=False,
        )
        markup = main_menu(False)
        await cb.message.answer("Вы зарегистрированы как обычный пользователь.", reply_markup=markup)
        await cb.answer()

@router.message()
async def handle_password(message: Message, state: FSMContext, db_session=None):
    if (await state.get_state()) != "awaiting_admin_password":
        return
    settings = Settings()
    if message.text.strip() == settings.ADMIN_PASSWORD:
        repo = UserRepository(db_session)
        await repo.create_or_update(
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            is_admin=True,
        )
        markup = main_menu(True)
        await message.answer("Вы зарегистрированы как администратор.", reply_markup=markup)
    else:
        # incorrect -> back to role selection
        from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
        kb = InlineKeyboardMarkup()
        kb.add(
            InlineKeyboardButton("Администратор", callback_data="role:admin"),
            InlineKeyboardButton("Обычный пользователь", callback_data="role:user"),
        )
        await message.answer("Неверный пароль. Выберите роль снова:", reply_markup=kb)
    await state.clear()
