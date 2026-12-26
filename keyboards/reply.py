from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

from utils.i18n import t

BTN_SEARCH = "🔍 Tekshirish (Baza)"
BTN_BLACKLIST = "📋 Qora ro'yxat"
BTN_REPORT = "🚨 Shikoyat yuborish"
BTN_PROFILES = "🛡 Reseller / Admin profillari"
BTN_NOMINATIONS = "🏆 Nominatsiyalar (Oy / Yil)"
BTN_APPEAL = "⚖️ Apellyatsiya"
BTN_HELP = "ℹ️ Qoidalar va Yordam"
BTN_LANG = "🌐 Til / Language"
BTN_ADMIN_PANEL = "⚙️ Admin Panel"

BTN_CANCEL = "❌ Bekor qilish"
BTN_SKIP = "⏭ O'tkazib yuborish"
BTN_DONE = "✅ Tayyor, davom etish"


def main_menu_keyboard(is_admin: bool = False, lang: str = "uz") -> ReplyKeyboardMarkup:
    rows = [
        [KeyboardButton(text=t(lang, "btn_search")), KeyboardButton(text=t(lang, "btn_blacklist"))],
        [KeyboardButton(text=t(lang, "btn_report")), KeyboardButton(text=t(lang, "btn_appeal"))],
        [KeyboardButton(text=t(lang, "btn_profiles")), KeyboardButton(text=t(lang, "btn_nominations"))],
        [KeyboardButton(text=t(lang, "btn_referral")), KeyboardButton(text=t(lang, "btn_lang"))],
        [KeyboardButton(text=t(lang, "btn_help")), KeyboardButton(text=t(lang, "btn_contact"))],
    ]
    if is_admin:
        rows.append([KeyboardButton(text=t(lang, "btn_admin_panel"))])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


def cancel_keyboard(allow_skip: bool = False, allow_done: bool = False, lang: str = "uz") -> ReplyKeyboardMarkup:
    rows: list[list[KeyboardButton]] = []
    if allow_done:
        rows.append([KeyboardButton(text=t(lang, "btn_done"))])
    if allow_skip:
        rows.append([KeyboardButton(text=t(lang, "btn_skip"))])
    rows.append([KeyboardButton(text=t(lang, "btn_cancel"))])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)
