from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def topics_inline(topics: list[tuple[int, str]]) -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup()
    for tid, name in topics:
        kb.add(InlineKeyboardButton(text=name, callback_data=f"topic:{tid}"))
    return kb
