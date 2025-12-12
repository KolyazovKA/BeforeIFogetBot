from aiogram import Router, F
from aiogram.types import Message
from src.bot.keyboards.menu import main_menu
from src.database.repositories.user import UserRepository

router = Router()

@router.message(F.text == "🏠 Меню")
async def menu_home(message: Message, db_session=None):
    repo = UserRepository(db_session)
    user = await repo.get_by_telegram_id(message.from_user.id)
    markup = main_menu(user.is_admin if user else False)
    await message.answer("Меню:", reply_markup=markup)
