from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from config import Config
from database.queries import Repository
from keyboards.inline import report_category_kb
from keyboards.reply import main_menu_keyboard
from middlewares.subscription import build_subscribe_keyboard, is_user_subscribed
from services.publisher import format_blacklist_text, format_profile_text, send_evidence_media
from states.forms import ReportState
from utils.i18n import DEFAULT_LANG, LANGUAGES, all_btn_texts, t

router = Router(name="start")


async def get_user_lang(repo: Repository, user_id: int | None) -> str:
    if not user_id:
        return DEFAULT_LANG
    lang = await repo.get_setting(f"lang:{user_id}", DEFAULT_LANG)
    return lang if lang in LANGUAGES else DEFAULT_LANG


def language_kb() -> InlineKeyboardMarkup:
    items = list(LANGUAGES.items())
    rows: list[list[InlineKeyboardButton]] = []
    for i in range(0, len(items), 2):
        row = [
            InlineKeyboardButton(text=label, callback_data=f"lang:{code}")
            for code, label in items[i : i + 2]
        ]
        rows.append(row)
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def send_welcome(message: Message, repo: Repository, config: Config) -> None:
    user = message.from_user
    lang = await get_user_lang(repo, user.id if user else None)
    is_admin = bool(user and await repo.is_admin(user.id, config.super_admin_ids))
    stats = await repo.get_stats()
    text = t(
        lang,
        "welcome",
        bl_count=stats["blacklist_approved"],
        prof_count=stats["profiles_approved"],
    )
    await message.answer(text, reply_markup=main_menu_keyboard(is_admin, lang))


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, repo: Repository, config: Config, bot: Bot) -> None:
    await state.clear()
    lang = await get_user_lang(repo, message.from_user.id if message.from_user else None)
    parts = (message.text or "").split(maxsplit=1)
    arg = parts[1].strip() if len(parts) > 1 else ""

    if arg.startswith("check_"):
        raw_id = arg.removeprefix("check_")
        if raw_id.isdigit():
            entry = await repo.get_blacklist_entry(int(raw_id))
            if entry and entry["status"] in {"approved", "resolved"}:
                await send_evidence_media(bot, message.chat.id, entry.get("evidence_json"))
                await message.answer(
                    format_blacklist_text(entry, config, for_channel=False),
                    disable_web_page_preview=True,
                )
                await send_welcome(message, repo, config)
                return
            await message.answer(t(lang, "not_found"))

    elif arg.startswith("prof_"):
        raw_pid = arg.removeprefix("prof_")
        if raw_pid.isdigit():
            profile = await repo.get_profile(int(raw_pid))
            if profile and profile["status"] == "approved":
                await message.answer(format_profile_text(profile), disable_web_page_preview=True)
                await send_welcome(message, repo, config)
                return

    elif arg == "report":
        await state.set_state(ReportState.category)
        await message.answer(t(lang, "report_category"), reply_markup=report_category_kb())
        return

    await send_welcome(message, repo, config)


@router.message(Command("lang"))
@router.message(F.text.in_(all_btn_texts("btn_lang")))
async def msg_lang(message: Message, repo: Repository) -> None:
    lang = await get_user_lang(repo, message.from_user.id if message.from_user else None)
    await message.answer(t(lang, "choose_lang"), reply_markup=language_kb())


@router.callback_query(F.data.startswith("lang:"))
async def cb_set_lang(callback: CallbackQuery, repo: Repository, config: Config) -> None:
    code = (callback.data or "").split(":", 1)[1]
    if code not in LANGUAGES:
        await callback.answer("Invalid language", show_alert=True)
        return
    await repo.set_setting(f"lang:{callback.from_user.id}", code)
    lang_name = LANGUAGES[code]
    await callback.answer(lang_name)
    if callback.message:
        is_admin = await repo.is_admin(callback.from_user.id, config.super_admin_ids)
        await callback.message.edit_text(t(code, "lang_saved", lang_name=lang_name))
        stats = await repo.get_stats()
        await callback.message.answer(
            t(
                code,
                "welcome",
                bl_count=stats["blacklist_approved"],
                prof_count=stats["profiles_approved"],
            ),
            reply_markup=main_menu_keyboard(is_admin, code),
        )


@router.callback_query(F.data == "check_subscription")
async def cb_check_subscription(callback: CallbackQuery, repo: Repository, config: Config, bot: Bot) -> None:
    user = callback.from_user
    lang = await get_user_lang(repo, user.id)
    subscribed = await is_user_subscribed(bot, config.channel_id, user.id)
    if not subscribed:
        await callback.answer(t(lang, "not_subscribed"), show_alert=True)
        if callback.message:
            await callback.message.edit_reply_markup(reply_markup=build_subscribe_keyboard(config.channel_url))
        return

    await callback.answer(t(lang, "subscribed_ok"))
    if callback.message:
        await callback.message.delete()
        is_admin = await repo.is_admin(user.id, config.super_admin_ids)
        await callback.message.answer(
            t(lang, "subscribed_welcome"),
            reply_markup=main_menu_keyboard(is_admin, lang),
        )


@router.message(Command("cancel"))
@router.message(F.text.in_(all_btn_texts("btn_cancel")))
async def msg_cancel(message: Message, state: FSMContext, repo: Repository, config: Config) -> None:
    await state.clear()
    lang = await get_user_lang(repo, message.from_user.id if message.from_user else None)
    is_admin = bool(message.from_user and await repo.is_admin(message.from_user.id, config.super_admin_ids))
    await message.answer(t(lang, "cancelled"), reply_markup=main_menu_keyboard(is_admin, lang))


@router.callback_query(F.data == "fsm_cancel")
async def cb_cancel(callback: CallbackQuery, state: FSMContext, repo: Repository, config: Config) -> None:
    await state.clear()
    lang = await get_user_lang(repo, callback.from_user.id)
    await callback.answer(t(lang, "cancelled_short"))
    is_admin = await repo.is_admin(callback.from_user.id, config.super_admin_ids)
    if callback.message:
        await callback.message.answer(t(lang, "cancelled"), reply_markup=main_menu_keyboard(is_admin, lang))


@router.message(Command("myid"))
async def cmd_myid(message: Message) -> None:
    uid = message.from_user.id if message.from_user else "Noma'lum"
    cid = message.chat.id
    await message.answer(
        f"🆔 <b>Sizning Telegram ID:</b> <code>{uid}</code>\n"
        f"💬 <b>Ushbu chat/guruh ID:</b> <code>{cid}</code>"
    )


@router.message(Command("help"))
@router.message(F.text.in_(all_btn_texts("btn_help")))
async def msg_help(message: Message, state: FSMContext, repo: Repository, config: Config) -> None:
    await state.clear()
    lang = await get_user_lang(repo, message.from_user.id if message.from_user else None)
    text = t(
        lang,
        "help",
        min_trades=config.min_reseller_trades,
        channel_url=config.channel_url,
    )
    await message.answer(text, disable_web_page_preview=True)
