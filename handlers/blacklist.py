import math
from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from config import Config
from database.queries import Repository
from keyboards.inline import blacklist_browser_kb, blacklist_entry_back_kb
from keyboards.reply import BTN_BLACKLIST
from utils.i18n import all_btn_texts
from services.publisher import format_blacklist_text, send_evidence_media
from utils.helpers import esc, format_card_display, format_phone_display

router = Router(name="blacklist")

PAGE_SIZE = 8


async def _render_blacklist_page(repo: Repository, filter_key: str, page: int) -> tuple[str, object]:
    total = await repo.count_blacklist(filter_key=filter_key)
    total_pages = max(1, math.ceil(total / PAGE_SIZE))
    page = max(0, min(page, total_pages - 1))
    entries = await repo.list_blacklist_paginated(
        filter_key=filter_key,
        limit=PAGE_SIZE,
        offset=page * PAGE_SIZE,
    )

    filter_titles = {
        "all": "Barcha yozuvlar",
        "scam": "🔴 Scam (Firibgarlar)",
        "problematic": "🟠 Muammoli shaxslar",
        "resolved": "✅ Hal qilinganlar",
    }
    title = filter_titles.get(filter_key, "Barcha yozuvlar")

    if not entries:
        text = (
            f"📋 <b>Qora ro'yxat — {title}</b>\n\n"
            "Hozircha bu bo'limda yozuvlar yo'q."
        )
    else:
        lines = [
            f"📋 <b>Qora ro'yxat — {title}</b>",
            f"Jami: <b>{total}</b> ta | Sahifa: <b>{page + 1}/{total_pages}</b>\n",
        ]
        for e in entries:
            ident = f"@{esc(e['target_username'])}" if e.get("target_username") else f"ID: <code>{e.get('target_tg_id') or '?'}</code>"
            card_str = format_card_display(e.get("card"), mask=True) if e.get("card") else "—"
            phone_str = format_phone_display(e.get("phone"), mask=True) if e.get("phone") else "—"
            lines.append(
                f"• <b>#{e['id']}</b> {ident} | 💳 <code>{card_str}</code> | 📱 <code>{phone_str}</code>"
            )
        lines.append("\nBatafsil ma'lumot va dalillarni ko'rish uchun kerakli yozuvni tanlang 👇")
        text = "\n".join(lines)

    kb = blacklist_browser_kb(entries, page=page, total_pages=total_pages, filter_key=filter_key)
    return text, kb


@router.message(Command("blacklist"))
@router.message(F.text.in_(all_btn_texts("btn_blacklist")))
async def open_blacklist(message: Message, state: FSMContext, repo: Repository) -> None:
    await state.clear()
    text, kb = await _render_blacklist_page(repo, filter_key="all", page=0)
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("bl_list:"))
async def paginate_blacklist(callback: CallbackQuery, repo: Repository) -> None:
    _, filter_key, page_str = callback.data.split(":")
    page = int(page_str)
    text, kb = await _render_blacklist_page(repo, filter_key=filter_key, page=page)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(text, reply_markup=kb)


@router.callback_query(F.data.startswith("bl_view:"))
async def view_blacklist_entry(
    callback: CallbackQuery,
    repo: Repository,
    config: Config,
    bot: Bot,
) -> None:
    _, entry_id_str, filter_key, page_str = callback.data.split(":")
    entry_id = int(entry_id_str)
    page = int(page_str)

    entry = await repo.get_blacklist_entry(entry_id)
    if not entry or entry["status"] not in {"approved", "resolved"}:
        await callback.answer("Yozuv topilmadi yoki o'chirilgan!", show_alert=True)
        return

    await callback.answer()
    if not callback.message:
        return

    await send_evidence_media(bot, callback.message.chat.id, entry.get("evidence_json"))
    await callback.message.answer(
        format_blacklist_text(entry, config),
        reply_markup=blacklist_entry_back_kb(filter_key, page),
        disable_web_page_preview=True,
    )
