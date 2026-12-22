from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

BTN_SEARCH = "🔍 Tekshirish (Baza)"
BTN_BLACKLIST = "📋 Qora ro'yxat"
BTN_REPORT = "🚨 Shikoyat yuborish"
BTN_PROFILES = "🛡 Reseller / Admin profillari"
BTN_NOMINATIONS = "🏆 Nominatsiyalar (Oy / Yil)"
BTN_APPEAL = "⚖️ Apellyatsiya"
BTN_HELP = "ℹ️ Qoidalar va Yordam"
BTN_ADMIN_PANEL = "⚙️ Admin Panel"

BTN_CANCEL = "❌ Bekor qilish"
BTN_SKIP = "⏭ O'tkazib yuborish"
BTN_DONE = "✅ Tayyor, davom etish"


def main_menu_keyboard(is_admin: bool = False) -> ReplyKeyboardMarkup:
    rows = [
        [KeyboardButton(text=BTN_SEARCH), KeyboardButton(text=BTN_BLACKLIST)],
        [KeyboardButton(text=BTN_REPORT), KeyboardButton(text=BTN_APPEAL)],
        [KeyboardButton(text=BTN_PROFILES), KeyboardButton(text=BTN_NOMINATIONS)],
        [KeyboardButton(text=BTN_HELP)],
    ]
    if is_admin:
        rows.append([KeyboardButton(text=BTN_ADMIN_PANEL)])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


def cancel_keyboard(allow_skip: bool = False, allow_done: bool = False) -> ReplyKeyboardMarkup:
    rows: list[list[KeyboardButton]] = []
    if allow_done:
        rows.append([KeyboardButton(text=BTN_DONE)])
    if allow_skip:
        rows.append([KeyboardButton(text=BTN_SKIP)])
    rows.append([KeyboardButton(text=BTN_CANCEL)])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)
