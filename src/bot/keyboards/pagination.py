from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def pagination(page: int, total_pages: int, prefix: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup()
    prev_disabled = page <= 1
    next_disabled = page >= total_pages
    if not prev_disabled:
        kb.insert(InlineKeyboardButton(text="◀️ Назад", callback_data=f"{prefix}:page:{page-1}"))
    kb.insert(InlineKeyboardButton(text=f"[{page}/{total_pages}]", callback_data="noop"))
    if not next_disabled:
        kb.insert(InlineKeyboardButton(text="Вперед ▶️", callback_data=f"{prefix}:page:{page+1}"))
    kb.add(InlineKeyboardButton(text="🏠 Меню", callback_data="menu:home"))
    return kb
