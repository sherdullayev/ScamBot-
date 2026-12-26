from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from database.queries import Repository
from keyboards.inline import nomination_vote_kb, nominations_list_kb
from keyboards.reply import BTN_NOMINATIONS
from utils.i18n import all_btn_texts
from utils.helpers import esc, role_badge

router = Router(name="nominations")


def _progress_bar(votes: int, total: int) -> str:
    if total == 0:
        return "░░░░░░░░░░ 0%"
    pct = round((votes / total) * 100)
    filled = round((votes / total) * 10)
    return f"{'█' * filled}{'░' * (10 - filled)} {pct}%"


async def _render_nomination_view(repo: Repository, nomination_id: int, user_id: int) -> tuple[str, object]:
    nom = await repo.get_nomination(nomination_id)
    if not nom:
        return "❌ Nominatsiya topilmadi.", None

    standings = await repo.get_nomination_standings(nomination_id)
    user_vote = await repo.get_user_vote(nomination_id, user_id)
    total_votes = sum(item["vote_count"] for item in standings)
    period_label = "📅 Oy nominatsiyasi" if nom["period_type"] == "monthly" else "🏅 Yil nominatsiyasi"
    status_label = "🟢 Ovoz berish ochiq" if nom["is_active"] else "🔒 Yakunlangan"

    lines = [
        f"🏆 <b>{esc(nom['title'])}</b>",
        f"{period_label} | {status_label}",
    ]
    if nom.get("description"):
        lines.append(f"📝 {esc(nom['description'])}")
    lines.append(f"\n👥 <b>Jami ovozlar:</b> {total_votes}\n")

    if not standings:
        lines.append("Hozircha nomzodlar qo'shilmagan.")
    else:
        for idx, item in enumerate(standings, start=1):
            uname = f"@{esc(item['username'])}" if item.get("username") else f"<code>{item['tg_id']}</code>"
            bar = _progress_bar(item["vote_count"], total_votes)
            lines.append(
                f"{idx}. <b>{esc(item['display_name'])}</b> ({uname})\n"
                f"    {role_badge(item['role_type'])} | {item['trades_count']}+ savdo\n"
                f"    {bar} (<b>{item['vote_count']}</b> ovoz)"
            )

    kb = nomination_vote_kb(nomination_id, standings, user_vote, bool(nom["is_active"]))
    return "\n".join(lines), kb


@router.message(Command("nominations"))
@router.message(F.text.in_(all_btn_texts("btn_nominations")))
async def open_nominations(message: Message, state: FSMContext, repo: Repository) -> None:
    await state.clear()
    nominations = await repo.list_nominations(active_only=False)
    if not nominations:
        top = await repo.list_approved_profiles(limit=10)
        if not top:
            await message.answer(
                "🏆 <b>Oy va Yil Nominatsiyalari</b>\n\n"
                "Hozircha faol nominatsiyalar va tasdiqlangan resellerlar yo'q."
            )
            return
        await message.answer(
            "🏆 <b>Oy va Yil Nominatsiyalari</b>\n\n"
            "Hozircha faol ovoz berish ochilmagan, lekin TOP resellerlar reytingini ko'rishingiz mumkin:",
            reply_markup=nominations_list_kb([], show_top=True),
        )
        return

    await message.answer(
        "🏆 <b>Oy va Yil Nominatsiyalari</b>\n\n"
        "Ovoz berish yoki natijalarni ko'rish uchun nominatsiyani tanlang:",
        reply_markup=nominations_list_kb(nominations[:10], show_top=True),
    )


@router.callback_query(F.data == "nom_back")
async def back_to_nominations(callback: CallbackQuery, repo: Repository) -> None:
    nominations = await repo.list_nominations(active_only=False)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            "🏆 <b>Oy va Yil Nominatsiyalari</b>\n\nNominatsiyani tanlang:",
            reply_markup=nominations_list_kb(nominations[:10], show_top=True),
        )


@router.callback_query(F.data.startswith("nom_open:"))
async def open_nomination_detail(callback: CallbackQuery, repo: Repository) -> None:
    nom_id = int(callback.data.split(":", 1)[1])
    text, kb = await _render_nomination_view(repo, nom_id, callback.from_user.id)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(text, reply_markup=kb, disable_web_page_preview=True)


@router.callback_query(F.data.startswith("nom_vote:"))
async def vote_nomination(callback: CallbackQuery, repo: Repository) -> None:
    _, nom_id_str, nominee_id_str = callback.data.split(":")
    nom_id = int(nom_id_str)
    nominee_id = int(nominee_id_str)

    nom = await repo.get_nomination(nom_id)
    if not nom or not nom["is_active"]:
        await callback.answer("Bu nominatsiyada ovoz berish yakunlangan!", show_alert=True)
        return

    ok = await repo.cast_vote(nom_id, nominee_id, callback.from_user.id)
    if not ok:
        await callback.answer("Siz bu nominatsiyada allaqachon ovoz bergansiz!", show_alert=True)
        return

    await callback.answer("✅ Ovozingiz qabul qilindi!")
    text, kb = await _render_nomination_view(repo, nom_id, callback.from_user.id)
    if callback.message:
        await callback.message.edit_text(text, reply_markup=kb, disable_web_page_preview=True)


@router.callback_query(F.data == "nom_top_resellers")
async def show_top_resellers(callback: CallbackQuery, repo: Repository) -> None:
    profiles = await repo.list_approved_profiles(limit=10)
    await callback.answer()
    if not callback.message:
        return
    if not profiles:
        await callback.message.answer("ℹ️ Hozircha tasdiqlangan resellerlar yo'q.")
        return

    medals = {1: "🥇", 2: "🥈", 3: "🥉"}
    lines = ["🏆 <b>TOP-10 Tasdiqlangan Reseller va Garantlar</b>\n"]
    for idx, p in enumerate(profiles, start=1):
        prefix = medals.get(idx, f"{idx}.")
        uname = f"@{esc(p['username'])}" if p.get("username") else f"<code>{p['tg_id']}</code>"
        lines.append(
            f"{prefix} <b>{esc(p['display_name'])}</b> ({uname}) — "
            f"<b>{p['trades_count']}+</b> savdo | {role_badge(p['role_type'])}"
        )
    await callback.message.answer("\n".join(lines), disable_web_page_preview=True)
