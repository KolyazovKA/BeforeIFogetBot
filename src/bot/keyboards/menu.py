from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def main_menu(is_admin: bool) -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton("📋 Просмотр информации")],
        [KeyboardButton("➕ Добавить запись"), KeyboardButton("✏️ Редактировать запись")],
    ], resize_keyboard=True)
    if is_admin:
        kb.add(KeyboardButton("📁 Управление темами"))
    return kb
