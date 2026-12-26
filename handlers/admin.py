import asyncio
import logging
from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from config import Config
from database.queries import Repository
from keyboards.inline import (
    admin_broadcast_confirm_kb,
    admin_nom_period_kb,
    admin_panel_kb,
)
from keyboards.reply import BTN_ADMIN_PANEL, BTN_SKIP, cancel_keyboard, main_menu_keyboard
from utils.i18n import all_btn_texts
from services.publisher import (
    publish_nomination_winner,
    publish_profile_to_channel,
)
from states.forms import (
    AdminBroadcastState,
    AdminManualEntryState,
    AdminNominationState,
    AdminRejectState,
)
from utils.helpers import esc, normalize_username

logger = logging.getLogger(__name__)
router = Router(name="admin")


async def _notify_user(bot: Bot, user_id: int, text: str) -> None:
    try:
        await bot.send_message(chat_id=user_id, text=text, disable_web_page_preview=True)
    except TelegramAPIError as exc:
        logger.info("Foydalanuvchiga (%s) xabar yuborilmadi: %s", user_id, exc)


async def _ensure_admin(callback: CallbackQuery, repo: Repository, config: Config) -> bool:
    if await repo.is_admin(callback.from_user.id, config.super_admin_ids):
        return True
    await callback.answer("⛔ Sizda admin huquqi yo'q!", show_alert=True)
    return False


# ------------------------------------------------------------------
# Admin Group: Qora ro'yxat arizalarini ko'rib chiqish
# ------------------------------------------------------------------
@router.callback_query(F.data.startswith("adm_bl:"))
async def review_blacklist(
    callback: CallbackQuery,
    state: FSMContext,
    repo: Repository,
    config: Config,
    bot: Bot,
) -> None:
    if not await _ensure_admin(callback, repo, config):
        return

    _, action, entry_id_str = callback.data.split(":")
    entry_id = int(entry_id_str)
    entry = await repo.get_blacklist_entry(entry_id)
    if not entry:
        await callback.answer("Yozuv topilmadi!", show_alert=True)
        return

    if entry["status"] != "pending":
        await callback.answer(f"Bu ariza allaqachon ko'rib chiqilgan ({entry['status']}).", show_alert=True)
        return

    reviewer = callback.from_user
    reviewer_label = f"@{esc(reviewer.username)}" if reviewer.username else esc(reviewer.full_name)

    if action in {"publish", "approve"}:
        # Qora ro'yxat kanalga tashlanmaydi — faqat bot bazasi va interfeysida ko'rinadi
        await repo.update_blacklist_status(
            entry_id,
            status="approved",
            reviewer_id=reviewer.id,
        )
        await callback.answer("✅ Tasdiqlandi va bot bazasiga qo'shildi!")

        status_note = "Botdagi Qora ro'yxat bazasiga qo'shildi"
        if callback.message:
            await callback.message.edit_text(
                (callback.message.html_text or "")
                + f"\n\n✅ <b>Qaror:</b> {status_note}\n👮 <b>Admin:</b> {reviewer_label}",
                reply_markup=None,
                disable_web_page_preview=True,
            )

        await _notify_user(
            bot,
            entry["reporter_id"],
            f"✅ <b>Sizning #{entry_id} raqamli shikoyatingiz tasdiqlandi!</b>\n"
            f"📌 Holat: {status_note}.",
        )
        return

    if action == "ban":
        await repo.update_blacklist_status(
            entry_id,
            status="rejected",
            reviewer_id=reviewer.id,
            reject_reason="Spam / yolg'on ariza",
        )
        await repo.set_user_ban(entry["reporter_id"], True)
        await callback.answer("🚫 Rad etildi va yuboruvchi bloklandi!")
        if callback.message:
            await callback.message.edit_text(
                (callback.message.html_text or "")
                + f"\n\n🚫 <b>Qaror:</b> Rad etildi va yuboruvchi ban qilindi\n👮 <b>Admin:</b> {reviewer_label}",
                reply_markup=None,
                disable_web_page_preview=True,
            )
        return

    if action == "reject":
        await state.set_state(AdminRejectState.waiting_reason)
        await state.update_data(
            reject_kind="blacklist",
            reject_id=entry_id,
            review_chat_id=callback.message.chat.id if callback.message else None,
            review_msg_id=callback.message.message_id if callback.message else None,
        )
        await callback.answer("Rad etish sababini yozing")
        if callback.message:
            await callback.message.reply(
                f"❌ <b>Ariza #{entry_id}</b> uchun rad etish sababini yozing (yoki <code>-</code> yuboring):"
            )


# ------------------------------------------------------------------
# Admin Group: Reseller / Garant arizalarini ko'rib chiqish
# ------------------------------------------------------------------
@router.callback_query(F.data.startswith("adm_prof:"))
async def review_profile(
    callback: CallbackQuery,
    state: FSMContext,
    repo: Repository,
    config: Config,
    bot: Bot,
) -> None:
    if not await _ensure_admin(callback, repo, config):
        return

    _, action, profile_id_str = callback.data.split(":")
    profile_id = int(profile_id_str)
    prof = await repo.get_profile(profile_id)
    if not prof:
        await callback.answer("Profil topilmadi!", show_alert=True)
        return
    if prof["status"] != "pending":
        await callback.answer(f"Bu ariza allaqachon ko'rib chiqilgan ({prof['status']}).", show_alert=True)
        return

    reviewer = callback.from_user
    reviewer_label = f"@{esc(reviewer.username)}" if reviewer.username else esc(reviewer.full_name)

    if action in {"publish", "approve"}:
        await repo.approve_profile(profile_id, reviewer_id=reviewer.id)
        updated_prof = await repo.get_profile(profile_id)
        channel_msg_id = None
        if action == "publish" and updated_prof:
            channel_msg_id = await publish_profile_to_channel(bot, config, updated_prof)
            if channel_msg_id:
                await repo.approve_profile(profile_id, reviewer_id=reviewer.id, channel_msg_id=channel_msg_id)

        await callback.answer("✅ Profil tasdiqlandi!")
        if callback.message:
            await callback.message.edit_text(
                (callback.message.html_text or "")
                + f"\n\n✅ <b>Qaror:</b> Tasdiqlandi\n👮 <b>Admin:</b> {reviewer_label}",
                reply_markup=None,
                disable_web_page_preview=True,
            )

        await _notify_user(
            bot,
            prof["tg_id"],
            "🎉 <b>Tabriklaymiz!</b>\n"
            "Sizning Reseller/Garant profilingiz tasdiqlandi va bazaga qo'shildi.\n"
            "Endi «🛡 Reseller / Admin profillari» bo'limida profilingizni ko'rishingiz mumkin!",
        )
        return

    if action == "reject":
        await state.set_state(AdminRejectState.waiting_reason)
        await state.update_data(
            reject_kind="profile",
            reject_id=profile_id,
            review_chat_id=callback.message.chat.id if callback.message else None,
            review_msg_id=callback.message.message_id if callback.message else None,
        )
        await callback.answer("Rad etish sababini yozing")
        if callback.message:
            await callback.message.reply(
                f"❌ <b>Profil arizasi #{profile_id}</b> uchun rad etish sababini yozing (yoki <code>-</code> yuboring):"
            )


# ------------------------------------------------------------------
# Admin Group: Reseller yangi savdo hisobotini tasdiqlash
# ------------------------------------------------------------------
@router.callback_query(F.data.startswith("adm_trade:"))
async def review_trade_log(
    callback: CallbackQuery,
    repo: Repository,
    config: Config,
    bot: Bot,
) -> None:
    if not await _ensure_admin(callback, repo, config):
        return

    _, action, log_id_str = callback.data.split(":")
    log_id = int(log_id_str)
    approved = action == "approve"
    log = await repo.review_trade_log(log_id, approved=approved, reviewer_id=callback.from_user.id)
    if not log:
        await callback.answer("Bu so'rov allaqachon ko'rib chiqilgan!", show_alert=True)
        return

    reviewer_label = f"@{esc(callback.from_user.username)}" if callback.from_user.username else esc(callback.from_user.full_name)
    decision = f"✅ +{log['trades_added']} savdo qo'shildi" if approved else "❌ Rad etildi"
    await callback.answer(decision)
    if callback.message:
        await callback.message.edit_text(
            (callback.message.html_text or "") + f"\n\n<b>Qaror:</b> {decision}\n👮 <b>Admin:</b> {reviewer_label}",
            reply_markup=None,
        )
    await _notify_user(
        bot,
        log["tg_id"],
        f"📈 <b>Savdo hisobotingiz (#{log_id}) bo'yicha qaror:</b> {decision}",
    )


# ------------------------------------------------------------------
# Admin Group: Apellyatsiyalarni ko'rib chiqish
# ------------------------------------------------------------------
@router.callback_query(F.data.startswith("adm_app:"))
async def review_appeal(
    callback: CallbackQuery,
    state: FSMContext,
    repo: Repository,
    config: Config,
    bot: Bot,
) -> None:
    if not await _ensure_admin(callback, repo, config):
        return

    _, action, appeal_id_str = callback.data.split(":")
    appeal_id = int(appeal_id_str)
    appeal = await repo.get_appeal(appeal_id)
    if not appeal:
        await callback.answer("Apellyatsiya topilmadi!", show_alert=True)
        return
    if appeal["status"] != "pending":
        await callback.answer("Bu apellyatsiya allaqachon ko'rib chiqilgan!", show_alert=True)
        return

    reviewer = callback.from_user
    reviewer_label = f"@{esc(reviewer.username)}" if reviewer.username else esc(reviewer.full_name)
    entry = await repo.get_blacklist_entry(appeal["blacklist_id"])

    if action == "resolve":
        await repo.update_appeal_status(appeal_id, status="resolved", reviewer_id=reviewer.id)
        await repo.update_blacklist_status(appeal["blacklist_id"], status="resolved", reviewer_id=reviewer.id)

        await callback.answer("✅ Hal qilindi deb belgilandi!")
        if callback.message:
            await callback.message.edit_text(
                (callback.message.html_text or "")
                + f"\n\n✅ <b>Qaror:</b> Hal qilindi (#halqilindi)\n👮 <b>Admin:</b> {reviewer_label}",
                reply_markup=None,
            )
        await _notify_user(
            bot,
            appeal["applicant_id"],
            f"✅ <b>Apellyatsiyangiz (#{appeal_id}) tasdiqlandi!</b>\n"
            f"#{appeal['blacklist_id']} raqamli yozuv «Hal qilindi» holatiga o'tkazildi.",
        )
        return

    if action == "delete":
        await repo.update_appeal_status(appeal_id, status="deleted_entry", reviewer_id=reviewer.id)
        await repo.update_blacklist_status(appeal["blacklist_id"], status="deleted", reviewer_id=reviewer.id)
        await callback.answer("🗑 Yozuv bazadan o'chirildi!")
        if callback.message:
            await callback.message.edit_text(
                (callback.message.html_text or "")
                + f"\n\n🗑 <b>Qaror:</b> Yozuv bazadan o'chirildi\n👮 <b>Admin:</b> {reviewer_label}",
                reply_markup=None,
            )
        await _notify_user(
            bot,
            appeal["applicant_id"],
            f"✅ <b>Apellyatsiyangiz (#{appeal_id}) qabul qilindi.</b>\n"
            f"#{appeal['blacklist_id']} raqamli yozuv bazadan o'chirildi.",
        )
        return

    if action == "reject":
        await state.set_state(AdminRejectState.waiting_reason)
        await state.update_data(
            reject_kind="appeal",
            reject_id=appeal_id,
            review_chat_id=callback.message.chat.id if callback.message else None,
            review_msg_id=callback.message.message_id if callback.message else None,
        )
        await callback.answer("Rad etish sababini yozing")
        if callback.message:
            await callback.message.reply(
                f"❌ <b>Apellyatsiya #{appeal_id}</b> uchun rad etish sababini yozing (yoki <code>-</code> yuboring):"
            )


@router.message(AdminRejectState.waiting_reason)
async def handle_reject_reason(
    message: Message,
    state: FSMContext,
    repo: Repository,
    config: Config,
    bot: Bot,
) -> None:
    if not message.from_user or not await repo.is_admin(message.from_user.id, config.super_admin_ids):
        return

    data = await state.get_data()
    raw = (message.text or "").strip()
    reason = "Dalillar yetarli emas" if raw == "-" or not raw else raw[:300]

    kind = data["reject_kind"]
    target_id = data["reject_id"]
    reviewer = message.from_user
    reviewer_label = f"@{esc(reviewer.username)}" if reviewer.username else esc(reviewer.full_name)

    if kind == "blacklist":
        entry = await repo.get_blacklist_entry(target_id)
        await repo.update_blacklist_status(target_id, status="rejected", reviewer_id=reviewer.id, reject_reason=reason)
        if entry:
            await _notify_user(
                bot,
                entry["reporter_id"],
                f"❌ <b>#{target_id} raqamli shikoyatingiz rad etildi.</b>\n📝 <b>Sabab:</b> {esc(reason)}",
            )
    elif kind == "profile":
        prof = await repo.get_profile(target_id)
        await repo.reject_profile(target_id, reviewer_id=reviewer.id, reason=reason)
        if prof:
            await _notify_user(
                bot,
                prof["tg_id"],
                f"❌ <b>Reseller/Garant arizangiz (#{target_id}) rad etildi.</b>\n📝 <b>Sabab:</b> {esc(reason)}",
            )
    elif kind == "appeal":
        appeal = await repo.get_appeal(target_id)
        await repo.update_appeal_status(target_id, status="rejected", reviewer_id=reviewer.id, admin_note=reason)
        if appeal:
            await _notify_user(
                bot,
                appeal["applicant_id"],
                f"❌ <b>Apellyatsiyangiz (#{target_id}) rad etildi.</b>\n📝 <b>Sabab:</b> {esc(reason)}",
            )

    review_chat_id = data.get("review_chat_id")
    review_msg_id = data.get("review_msg_id")
    if review_chat_id and review_msg_id:
        try:
            await bot.edit_message_reply_markup(chat_id=review_chat_id, message_id=review_msg_id, reply_markup=None)
        except TelegramAPIError:
            pass

    await state.clear()
    await message.answer(f"❌ Rad etildi ({reviewer_label}). Sabab: {esc(reason)}")


# ------------------------------------------------------------------
# /admin & Admin Boshqaruv Paneli
# ------------------------------------------------------------------
async def _show_admin_panel(target: Message, repo: Repository, config: Config) -> None:
    force_sub = (await repo.get_setting("force_subscribe", "1")) == "1"
    await target.answer(
        "⚙️ <b>Administrator Boshqaruv Paneli</b>\n\nKerakli bo'limni tanlang:",
        reply_markup=admin_panel_kb(force_sub),
    )


@router.message(Command("admin"))
@router.message(F.text.in_(all_btn_texts("btn_admin_panel")))
async def open_admin_panel(message: Message, state: FSMContext, repo: Repository, config: Config) -> None:
    if not message.from_user or not await repo.is_admin(message.from_user.id, config.super_admin_ids):
        await message.answer("⛔ Bu bo'lim faqat administratorlar uchun.")
        return
    await state.clear()
    await _show_admin_panel(message, repo, config)


@router.callback_query(F.data == "adm_menu:stats")
async def cb_admin_stats(callback: CallbackQuery, repo: Repository, config: Config) -> None:
    if not await _ensure_admin(callback, repo, config):
        return
    s = await repo.get_stats()
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            "📊 <b>Bot Statistikasi</b>\n\n"
            f"👥 Jami foydalanuvchilar: <b>{s['users']}</b> (Bloklangan: {s['banned_users']})\n"
            f"🚨 Qora ro'yxat (faol): <b>{s['blacklist_approved']}</b>\n"
            f"✅ Hal qilingan yozuvlar: <b>{s['blacklist_resolved']}</b>\n"
            f"⏳ Kutilayotgan shikoyatlar: <b>{s['blacklist_pending']}</b>\n"
            f"🛡 Tasdiqlangan Reseller/Garantlar: <b>{s['profiles_approved']}</b>\n"
            f"📝 Kutilayotgan profil arizalari: <b>{s['profiles_pending']}</b>\n"
            f"⚖️ Kutilayotgan apellyatsiyalar: <b>{s['appeals_pending']}</b>\n"
            f"🏆 Faol nominatsiyalar: <b>{s['active_nominations']}</b>"
        )


@router.callback_query(F.data == "adm_menu:toggle_sub")
async def cb_toggle_sub(callback: CallbackQuery, repo: Repository, config: Config) -> None:
    if not await _ensure_admin(callback, repo, config):
        return
    current = (await repo.get_setting("force_subscribe", "1")) == "1"
    new_val = "0" if current else "1"
    await repo.set_setting("force_subscribe", new_val)
    await callback.answer("Sozlama yangilandi!")
    if callback.message:
        await callback.message.edit_reply_markup(reply_markup=admin_panel_kb(new_val == "1"))


# --- Broadcast ---
@router.callback_query(F.data == "adm_menu:broadcast")
async def cb_start_broadcast(callback: CallbackQuery, state: FSMContext, repo: Repository, config: Config) -> None:
    if not await _ensure_admin(callback, repo, config):
        return
    await state.set_state(AdminBroadcastState.waiting_message)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            "📢 Barcha foydalanuvchilarga yuboriladigan xabarni (matn, rasm yoki video) yuboring:",
            reply_markup=cancel_keyboard(),
        )


@router.message(AdminBroadcastState.waiting_message)
async def receive_broadcast_msg(message: Message, state: FSMContext) -> None:
    await state.update_data(bc_chat_id=message.chat.id, bc_msg_id=message.message_id)
    await state.set_state(AdminBroadcastState.confirm)
    await message.answer("Yuqoridagi xabar barcha faol foydalanuvchilarga yuborilsinmi?", reply_markup=admin_broadcast_confirm_kb())


@router.callback_query(AdminBroadcastState.confirm, F.data == "adm_bc_send")
async def execute_broadcast(
    callback: CallbackQuery,
    state: FSMContext,
    repo: Repository,
    config: Config,
    bot: Bot,
) -> None:
    if not await _ensure_admin(callback, repo, config):
        return
    data = await state.get_data()
    await state.clear()
    await callback.answer("Xabar tarqatilmoqda...")

    user_ids = await repo.get_all_active_user_ids()
    sent, failed = 0, 0
    for uid in user_ids:
        try:
            await bot.copy_message(chat_id=uid, from_chat_id=data["bc_chat_id"], message_id=data["bc_msg_id"])
            sent += 1
        except TelegramAPIError:
            failed += 1
        await asyncio.sleep(0.04)

    if callback.message:
        await callback.message.answer(
            f"📢 <b>Xabar tarqatish yakunlandi!</b>\n✅ Yuborildi: {sent}\n❌ Yetib bormadi: {failed}",
            reply_markup=main_menu_keyboard(True),
        )


# --- Nominatsiya yaratish va yopish ---
@router.callback_query(F.data == "adm_menu:new_nom")
async def cb_new_nom(callback: CallbackQuery, state: FSMContext, repo: Repository, config: Config) -> None:
    if not await _ensure_admin(callback, repo, config):
        return
    await state.set_state(AdminNominationState.period_type)
    await callback.answer()
    if callback.message:
        await callback.message.answer("🏆 Nominatsiya turini tanlang:", reply_markup=admin_nom_period_kb())


@router.callback_query(AdminNominationState.period_type, F.data.startswith("adm_nom_per:"))
async def pick_nom_period(callback: CallbackQuery, state: FSMContext) -> None:
    period = callback.data.split(":", 1)[1]
    await state.update_data(period_type=period)
    await state.set_state(AdminNominationState.title)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            "Nominatsiya sarlavhasini kiriting (masalan: <code>Dekabr oyining eng yaxshi reselleri</code>):",
            reply_markup=cancel_keyboard(),
        )


@router.message(AdminNominationState.title)
async def enter_nom_title(message: Message, state: FSMContext) -> None:
    title = (message.text or "").strip()
    if len(title) < 4:
        await message.answer("⚠️ Sarlavha kamida 4 ta belgidan iborat bo'lsin.")
        return
    await state.update_data(title=title[:120])
    await state.set_state(AdminNominationState.description)
    await message.answer(
        "Qisqacha tavsif kiriting (yoki «O'tkazib yuborish» ni bosing):",
        reply_markup=cancel_keyboard(allow_skip=True),
    )


@router.message(AdminNominationState.description)
async def enter_nom_desc(message: Message, state: FSMContext, repo: Repository) -> None:
    raw = (message.text or "").strip()
    desc = None if raw == BTN_SKIP else raw[:400]
    await state.update_data(description=desc)
    await state.set_state(AdminNominationState.nominees)

    profiles = await repo.list_approved_profiles(limit=25)
    if not profiles:
        await state.clear()
        await message.answer("❌ Hozircha tasdiqlangan Reseller/Garantlar yo'q, avval kamida bitta profil tasdiqlang.", reply_markup=main_menu_keyboard(True))
        return

    lines = ["Nomzod sifatida qo'shiladigan profil ID larini vergul bilan kiriting (yoki <code>ALL</code> deb yozing — barchasi qo'shiladi):\n"]
    for p in profiles:
        uname = f"@{esc(p['username'])}" if p.get("username") else str(p["tg_id"])
        lines.append(f"• ID <code>{p['id']}</code> — {esc(p['display_name'])} ({uname}, {p['trades_count']}+ savdo)")
    await message.answer("\n".join(lines), reply_markup=cancel_keyboard())


@router.message(AdminNominationState.nominees)
async def create_nomination_finish(message: Message, state: FSMContext, repo: Repository) -> None:
    raw = (message.text or "").strip()
    data = await state.get_data()

    if raw.upper() == "ALL":
        profiles = await repo.list_approved_profiles(limit=20)
        nominee_ids = [p["id"] for p in profiles]
    else:
        nominee_ids = [int(x.strip()) for x in raw.split(",") if x.strip().isdigit()]

    if not nominee_ids:
        await message.answer("⚠️ Kamida bitta profil ID sini kiriting yoki <code>ALL</code> yozing.")
        return

    nom_id = await repo.create_nomination(
        title=data["title"],
        period_type=data["period_type"],
        description=data.get("description"),
        created_by=message.from_user.id if message.from_user else 0,
        nominee_profile_ids=nominee_ids,
    )
    await state.clear()
    await message.answer(
        f"✅ <b>Nominatsiya #{nom_id} yaratildi!</b>\n"
        f"Nomzodlar soni: {len(nominee_ids)} ta. Foydalanuvchilar endi ovoz bera oladi.",
        reply_markup=main_menu_keyboard(True),
    )


@router.callback_query(F.data == "adm_menu:close_nom")
async def cb_close_nom_list(callback: CallbackQuery, repo: Repository, config: Config) -> None:
    if not await _ensure_admin(callback, repo, config):
        return
    active = await repo.list_nominations(active_only=True)
    await callback.answer()
    if not callback.message:
        return
    if not active:
        await callback.message.answer("ℹ️ Hozircha yopish uchun faol nominatsiya yo'q.")
        return

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"🔒 Yopish: {n['title']}", callback_data=f"adm_close_nom:{n['id']}")]
            for n in active
        ]
    )
    await callback.message.answer("Yopib, g'olibini e'lon qilmoqchi bo'lgan nominatsiyani tanlang:", reply_markup=kb)


@router.callback_query(F.data.startswith("adm_close_nom:"))
async def cb_close_nom_execute(
    callback: CallbackQuery,
    repo: Repository,
    config: Config,
    bot: Bot,
) -> None:
    if not await _ensure_admin(callback, repo, config):
        return
    nom_id = int(callback.data.split(":", 1)[1])
    nom = await repo.get_nomination(nom_id)
    if not nom or not nom["is_active"]:
        await callback.answer("Allaqachon yopilgan!", show_alert=True)
        return

    winner = await repo.close_nomination(nom_id)
    await publish_nomination_winner(bot, config, nom, winner)
    await callback.answer("🔒 Nominatsiya yopildi va kanalga e'lon qilindi!")
    if callback.message:
        w_name = esc(winner["display_name"]) if winner else "Yo'q"
        await callback.message.edit_text(f"🏆 <b>{esc(nom['title'])}</b> yopildi.\nG'olib: <b>{w_name}</b>")


# --- Ban / Unban / Moderator / Delete Blacklist / Admin Profile ---
@router.callback_query(F.data.in_({"adm_menu:ban", "adm_menu:unban", "adm_menu:add_mod", "adm_menu:del_mod", "adm_menu:del_bl", "adm_menu:add_admin_prof"}))
async def cb_admin_manual_prompt(callback: CallbackQuery, state: FSMContext, repo: Repository, config: Config) -> None:
    if not await _ensure_admin(callback, repo, config):
        return

    action = callback.data.split(":", 1)[1]
    user_id = callback.from_user.id

    if action in {"add_mod", "del_mod", "add_admin_prof"} and user_id not in config.super_admin_ids:
        await callback.answer("⛔ Bu amal faqat Super Admin uchun!", show_alert=True)
        return

    prompts = {
        "ban": (AdminManualEntryState.waiting_ban_id, "🚫 Bloklanadigan foydalanuvchi Telegram ID sini kiriting:"),
        "unban": (AdminManualEntryState.waiting_unban_id, "✅ Bandan chiqariladigan foydalanuvchi Telegram ID sini kiriting:"),
        "add_mod": (AdminManualEntryState.waiting_mod_id, "👮 Moderator qilinadigan foydalanuvchi Telegram ID sini kiriting:"),
        "del_mod": (AdminManualEntryState.waiting_remove_mod_id, "➖ Moderatorlikdan olinadigan Telegram ID ni kiriting:"),
        "del_bl": (AdminManualEntryState.waiting_delete_bl_id, "🗑 Bazadan o'chiriladigan Qora ro'yxat yozuv raqamini (#ID) kiriting:"),
        "add_admin_prof": (
            AdminManualEntryState.waiting_promote_reseller,
            "👑 Rasmiy Admin profil yaratish uchun quyidagi formatda yuboring:\n"
            "<code>TG_ID | @username | Ko'rinadigan ism | Yo'nalish</code>\n\n"
            "Masalan: <code>123456789 | @admin_uz | Aziz Admin | Rasmiy Garant & Tekshiruvchi</code>",
        ),
    }
    target_state, text = prompts[action]
    await state.set_state(target_state)
    await callback.answer()
    if callback.message:
        await callback.message.answer(text, reply_markup=cancel_keyboard())


@router.message(AdminManualEntryState.waiting_ban_id)
async def exec_ban(message: Message, state: FSMContext, repo: Repository) -> None:
    raw = (message.text or "").strip()
    if not raw.isdigit():
        await message.answer("⚠️ To'g'ri raqamli Telegram ID kiriting.")
        return
    await repo.set_user_ban(int(raw), True)
    await state.clear()
    await message.answer(f"🚫 <code>{raw}</code> bloklandi.", reply_markup=main_menu_keyboard(True))


@router.message(AdminManualEntryState.waiting_unban_id)
async def exec_unban(message: Message, state: FSMContext, repo: Repository) -> None:
    raw = (message.text or "").strip()
    if not raw.isdigit():
        await message.answer("⚠️ To'g'ri raqamli Telegram ID kiriting.")
        return
    await repo.set_user_ban(int(raw), False)
    await state.clear()
    await message.answer(f"✅ <code>{raw}</code> bandan chiqarildi.", reply_markup=main_menu_keyboard(True))


@router.message(AdminManualEntryState.waiting_mod_id)
async def exec_add_mod(message: Message, state: FSMContext, repo: Repository) -> None:
    raw = (message.text or "").strip()
    if not raw.isdigit():
        await message.answer("⚠️ To'g'ri raqamli Telegram ID kiriting.")
        return
    uid = int(raw)
    if not await repo.get_user(uid):
        await repo.upsert_user(uid, None, f"Moderator {uid}")
    await repo.set_user_role(uid, "moderator")
    await state.clear()
    await message.answer(f"👮 <code>{uid}</code> moderator etib tayinlandi.", reply_markup=main_menu_keyboard(True))


@router.message(AdminManualEntryState.waiting_remove_mod_id)
async def exec_del_mod(message: Message, state: FSMContext, repo: Repository) -> None:
    raw = (message.text or "").strip()
    if not raw.isdigit():
        await message.answer("⚠️ To'g'ri raqamli Telegram ID kiriting.")
        return
    await repo.set_user_role(int(raw), "user")
    await state.clear()
    await message.answer(f"➖ <code>{raw}</code> oddiy foydalanuvchiga tushirildi.", reply_markup=main_menu_keyboard(True))


@router.message(AdminManualEntryState.waiting_delete_bl_id)
async def exec_del_bl(message: Message, state: FSMContext, repo: Repository) -> None:
    raw = (message.text or "").strip().lstrip("#")
    if not raw.isdigit():
        await message.answer("⚠️ Yozuv ID raqamini kiriting.")
        return
    entry_id = int(raw)
    entry = await repo.get_blacklist_entry(entry_id)
    if not entry:
        await message.answer("❌ Bunday yozuv topilmadi.")
        return
    await repo.update_blacklist_status(
        entry_id,
        status="deleted",
        reviewer_id=message.from_user.id if message.from_user else 0,
    )
    await state.clear()
    await message.answer(f"🗑 Qora ro'yxat #{entry_id} o'chirildi.", reply_markup=main_menu_keyboard(True))


@router.message(AdminManualEntryState.waiting_promote_reseller)
async def exec_add_admin_profile(message: Message, state: FSMContext, repo: Repository) -> None:
    parts = [p.strip() for p in (message.text or "").split("|")]
    if len(parts) < 4 or not parts[0].isdigit():
        await message.answer(
            "⚠️ Format noto'g'ri. Namuna:\n"
            "<code>123456789 | @admin_uz | Aziz Admin | Rasmiy Garant</code>"
        )
        return

    tg_id = int(parts[0])
    username = normalize_username(parts[1])
    display_name = parts[2]
    specialty = parts[3]

    pid = await repo.upsert_profile_application(
        tg_id=tg_id,
        username=username,
        display_name=display_name,
        role_type="admin",
        specialty=specialty,
        claimed_trades=100,
        reviews_url=None,
        bio="Loyiha rasmiy administratori",
        evidence_json="[]",
        status="approved",
        reviewer_id=message.from_user.id if message.from_user else 0,
    )
    await state.clear()
    await message.answer(
        f"👑 Admin profil #{pid} ({esc(display_name)}) yaratildi va tasdiqlandi!",
        reply_markup=main_menu_keyboard(True),
    )


# ------------------------------------------------------------------
# Majburiy obuna kanallari / guruhlarini boshqarish
# ------------------------------------------------------------------
from aiogram.fsm.state import State, StatesGroup
from services.referrals import (
    add_required_channel,
    get_required_channels,
    remove_required_channel,
)


class AdminReqChannelState(StatesGroup):
    waiting_channel = State()


def _req_channels_kb(channels: list[dict[str, str]]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for idx, ch in enumerate(channels):
        title = ch.get("title") or ch["id"]
        rows.append([InlineKeyboardButton(text=f"🗑 O'chirish: {title}", callback_data=f"adm_req_del:{idx}")])
    rows.append([InlineKeyboardButton(text="➕ Kanal / Guruh qo'shish", callback_data="adm_req_add")])
    rows.append([InlineKeyboardButton(text="✖️ Yopish", callback_data="fsm_cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


@router.callback_query(F.data == "adm_menu:req_channels")
async def cb_adm_req_channels(callback: CallbackQuery, repo: Repository, config: Config) -> None:
    if not await repo.is_admin(callback.from_user.id, config.super_admin_ids):
        await callback.answer("⛔️ Ruxsat yo'q!", show_alert=True)
        return
    channels = await get_required_channels(repo, config)
    if channels:
        text = "🔐 <b>Majburiy obuna kanallari va guruhlari:</b>\n\n" + "\n".join(
            f"{i}. <b>{esc(c.get('title') or c['id'])}</b> — <code>{esc(c['id'])}</code>\n   🔗 {esc(c['url'])}"
            for i, c in enumerate(channels, 1)
        )
    else:
        text = "🔐 <b>Majburiy obuna ro'yxati hozircha bo'sh.</b>"
    await callback.answer()
    if callback.message:
        await callback.message.answer(text, reply_markup=_req_channels_kb(channels), disable_web_page_preview=True)


@router.callback_query(F.data == "adm_req_add")
async def cb_adm_req_add(callback: CallbackQuery, state: FSMContext, repo: Repository, config: Config) -> None:
    if not await repo.is_admin(callback.from_user.id, config.super_admin_ids):
        await callback.answer("⛔️ Ruxsat yo'q!", show_alert=True)
        return
    await state.set_state(AdminReqChannelState.waiting_channel)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            "➕ <b>Yangi majburiy kanal yoki guruhni yuboring:</b>\n\n"
            "Format (har biri <code>|</code> bilan ajratilgan):\n"
            "<code>@kanal_username | https://t.me/kanal_username | Kanal nomi</code>\n\n"
            "Yoki shaxsiy guruh uchun:\n"
            "<code>-1001234567890 | https://t.me/+invite_link | Guruh nomi</code>\n\n"
            "<i>⚠️ Bot o'sha kanal/guruhda admin bo'lishi shart!</i>",
            reply_markup=cancel_keyboard(),
        )


@router.message(AdminReqChannelState.waiting_channel)
async def msg_adm_req_add(message: Message, state: FSMContext, repo: Repository, config: Config) -> None:
    if not message.from_user or not await repo.is_admin(message.from_user.id, config.super_admin_ids):
        return
    raw = (message.text or "").strip()
    parts = [p.strip() for p in raw.split("|")]
    if len(parts) < 2:
        await message.answer(
            "⚠️ Format noto'g'ri. Namuna:\n"
            "<code>@uzscambase | https://t.me/uzscambase | UzScamBase</code>"
        )
        return
    chat_id = parts[0]
    url = parts[1]
    title = parts[2] if len(parts) >= 3 and parts[2] else chat_id
    channels = await add_required_channel(repo, config, chat_id, url, title)
    await state.clear()
    await message.answer(
        f"✨ <b>Qo'shildi!</b> Jami majburiy kanallar/guruhlar: <b>{len(channels)}</b> ta.",
        reply_markup=_req_channels_kb(channels),
    )


@router.callback_query(F.data.startswith("adm_req_del:"))
async def cb_adm_req_del(callback: CallbackQuery, repo: Repository, config: Config) -> None:
    if not await repo.is_admin(callback.from_user.id, config.super_admin_ids):
        await callback.answer("⛔️ Ruxsat yo'q!", show_alert=True)
        return
    raw_idx = (callback.data or "").split(":", 1)[1]
    if not raw_idx.isdigit():
        await callback.answer()
        return
    channels = await remove_required_channel(repo, config, int(raw_idx))
    await callback.answer("🗑 O'chirildi!")
    if callback.message:
        if channels:
            text = "🔐 <b>Majburiy obuna kanallari va guruhlari:</b>\n\n" + "\n".join(
                f"{i}. <b>{esc(c.get('title') or c['id'])}</b> — <code>{esc(c['id'])}</code>\n   🔗 {esc(c['url'])}"
                for i, c in enumerate(channels, 1)
            )
        else:
            text = "🔐 <b>Majburiy obuna ro'yxati hozircha bo'sh.</b>"
        await callback.message.edit_text(text, reply_markup=_req_channels_kb(channels), disable_web_page_preview=True)


# ------------------------------------------------------------------
# Referal tugash sanasini belgilash
# ------------------------------------------------------------------
class AdminRefDeadlineState(StatesGroup):
    waiting_date = State()


@router.callback_query(F.data == "adm_menu:ref_deadline")
async def cb_adm_ref_deadline(callback: CallbackQuery, state: FSMContext, repo: Repository, config: Config) -> None:
    if not await repo.is_admin(callback.from_user.id, config.super_admin_ids):
        await callback.answer("⛔️ Ruxsat yo'q!", show_alert=True)
        return
    current = await repo.get_setting("ref_deadline", "Belgilanmagan")
    await state.set_state(AdminRefDeadlineState.waiting_date)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            f"📅 <b>Hozirgi referal tugash sanasi:</b> <code>{esc(current)}</code>\n\n"
            "Yangi sanani yuboring (masalan: <code>14.01.2027</code> yoki <code>2027-01-14</code>):",
            reply_markup=cancel_keyboard(),
        )


@router.message(AdminRefDeadlineState.waiting_date)
async def msg_adm_ref_deadline(message: Message, state: FSMContext, repo: Repository, config: Config) -> None:
    if not message.from_user or not await repo.is_admin(message.from_user.id, config.super_admin_ids):
        return
    new_date = (message.text or "").strip()
    if not new_date:
        await message.answer("⚠️ Iltimos, sanani yuboring.")
        return
    await repo.set_setting("ref_deadline", new_date)
    await state.clear()
    await message.answer(
        f"✨ Referal tugash sanasi yangilandi: <b>{esc(new_date)}</b>",
        reply_markup=main_menu_keyboard(True),
    )
