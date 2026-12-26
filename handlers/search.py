from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    InlineQuery,
    InlineQueryResultArticle,
    InputTextMessageContent,
    Message,
)

from config import Config
from database.queries import Repository
from keyboards.reply import BTN_SEARCH, cancel_keyboard, main_menu_keyboard
from utils.i18n import all_btn_texts
from services.publisher import format_blacklist_text, format_profile_text, send_evidence_media
from states.forms import SearchState
from utils.helpers import esc, normalize_username, not_command, parse_search_query

router = Router(name="search")


@router.message(Command("search", "check"))
@router.message(F.text.in_(all_btn_texts("btn_search")))
async def start_search(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(SearchState.waiting_query)
    await message.answer(
        "🔍 <b>Baza bo'yicha tekshirish</b>\n\n"
        "Tekshirmoqchi bo'lgan shaxsning quyidagi ma'lumotlaridan birini yuboring:\n"
        "• <code>@username</code> yoki profil havolasi\n"
        "• Telegram raqamli <code>ID</code>\n"
        "• Telefon raqam (<code>+998901234567</code>)\n"
        "• Karta raqam (to'liq yoki oxirgi 8 ta raqami)\n"
        "• Yoki gumondorning xabarini shu yerga <b>Forward</b> qiling!",
        reply_markup=cancel_keyboard(),
    )


@router.message(SearchState.waiting_query, not_command)
async def process_search(message: Message, state: FSMContext, repo: Repository, config: Config, bot: Bot) -> None:
    tg_id: int | None = None
    username: str | None = None
    digits: str | None = None
    raw = (message.text or "").strip()

    if message.forward_from:
        tg_id = message.forward_from.id
        username = normalize_username(message.forward_from.username)
    elif raw:
        parsed = parse_search_query(raw)
        tg_id = parsed["tg_id"]  # type: ignore[assignment]
        username = parsed["username"]  # type: ignore[assignment]
        digits = parsed["digits"]  # type: ignore[assignment]
    else:
        await message.answer("⚠️ Matn yuboring yoki foydalanuvchi xabarini forward qiling.")
        return

    bl_matches = await repo.search_blacklist(tg_id=tg_id, username=username, digits=digits, raw=raw)
    prof_matches = await repo.search_profiles(tg_id=tg_id, username=username)

    await state.clear()
    is_admin = bool(message.from_user and await repo.is_admin(message.from_user.id, config.super_admin_ids))
    menu_kb = main_menu_keyboard(is_admin)

    if not bl_matches and not prof_matches:
        await message.answer(
            "⚪ <b>Bazada ma'lumot topilmadi.</b>\n\n"
            "Bu shaxs qora ro'yxatda ham, tasdiqlangan resellerlar ro'yxatida ham yo'q.\n"
            "⚠️ Katta summali savdolarda albatta rasmiy garantlardan foydalaning!",
            reply_markup=menu_kb,
        )
        return

    for prof in prof_matches:
        await message.answer(format_profile_text(prof), reply_markup=menu_kb, disable_web_page_preview=True)

    for idx, entry in enumerate(bl_matches[:3]):
        if idx == 0:
            await send_evidence_media(bot, message.chat.id, entry.get("evidence_json"))
        await message.answer(
            format_blacklist_text(entry, config, for_channel=False),
            reply_markup=menu_kb,
            disable_web_page_preview=True,
        )


@router.inline_query()
async def inline_search(inline_query: InlineQuery, repo: Repository, config: Config) -> None:
    query = inline_query.query.strip()
    if len(query) < 3:
        await inline_query.answer(
            results=[],
            switch_pm_text="Tekshirish uchun @username, ID yoki karta yozing...",
            switch_pm_parameter="start",
            cache_time=5,
        )
        return

    parsed = parse_search_query(query)
    bl_matches = await repo.search_blacklist(
        tg_id=parsed["tg_id"],  # type: ignore[arg-type]
        username=parsed["username"],  # type: ignore[arg-type]
        digits=parsed["digits"],  # type: ignore[arg-type]
        raw=query,
    )
    prof_matches = await repo.search_profiles(
        tg_id=parsed["tg_id"],  # type: ignore[arg-type]
        username=parsed["username"],  # type: ignore[arg-type]
    )

    results: list[InlineQueryResultArticle] = []
    for prof in prof_matches[:5]:
        results.append(
            InlineQueryResultArticle(
                id=f"prof_{prof['id']}",
                title=f"✅ {prof['display_name']} — Tasdiqlangan ({prof['trades_count']}+ savdo)",
                description=f"{prof['specialty']}",
                input_message_content=InputTextMessageContent(
                    message_text=format_profile_text(prof),
                    parse_mode="HTML",
                    disable_web_page_preview=True,
                ),
            )
        )

    for entry in bl_matches[:5]:
        ident = f"@{entry['target_username']}" if entry.get("target_username") else f"ID:{entry.get('target_tg_id')}"
        results.append(
            InlineQueryResultArticle(
                id=f"bl_{entry['id']}",
                title=f"🚨 QORA RO'YXAT #{entry['id']} — {ident}",
                description=f"{entry['category'].upper()} | Zarar: {entry.get('amount') or '—'}",
                input_message_content=InputTextMessageContent(
                    message_text=format_blacklist_text(entry, config, for_channel=True),
                    parse_mode="HTML",
                    disable_web_page_preview=True,
                ),
            )
        )

    if not results:
        results.append(
            InlineQueryResultArticle(
                id="not_found",
                title=f"⚪ '{query}' bazada topilmadi",
                description="Qora ro'yxatda ham, tasdiqlangan profillar orasida ham yo'q",
                input_message_content=InputTextMessageContent(
                    message_text=(
                        f"🔍 <b>Tekshiruv:</b> <code>{esc(query)}</code>\n"
                        "⚪ @uzscambase bazasida ushbu ma'lumot bo'yicha yozuv topilmadi.\n"
                        "⚠️ Ehtiyotkorlik yuzasidan rasmiy garant xizmatidan foydalaning."
                    ),
                    parse_mode="HTML",
                ),
            )
        )

    await inline_query.answer(results=results, cache_time=10, is_personal=False)
