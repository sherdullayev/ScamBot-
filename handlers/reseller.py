from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from config import Config
from database.queries import Repository
from keyboards.inline import (
    admin_profile_review_kb,
    admin_trade_review_kb,
    profiles_hub_kb,
    reseller_confirm_kb,
    reseller_role_kb,
)
from keyboards.reply import BTN_DONE, BTN_PROFILES, BTN_SKIP, cancel_keyboard, main_menu_keyboard
from utils.i18n import all_btn_texts
from services.publisher import format_profile_text, send_evidence_media
from states.forms import ResellerApplyState, TradeLogState
from utils.helpers import dump_evidence, esc, not_command, role_badge
from utils.media import append_fsm_media, extract_media_item

router = Router(name="reseller")


@router.message(Command("reseller", "profiles"))
@router.message(F.text.in_(all_btn_texts("btn_profiles")))
async def open_profiles_hub(message: Message, state: FSMContext, repo: Repository) -> None:
    await state.clear()
    user = message.from_user
    prof = await repo.get_profile_by_tg_id(user.id) if user else None
    has_approved = bool(prof and prof["status"] == "approved")
    await message.answer(
        "🛡 <b>Tasdiqlangan Reseller, Garant va Admin profillari</b>\n\n"
        "• Ro'yxatdan ishonchli savdogarlarni ko'rishingiz mumkin\n"
        "• 50+ savdo dalili bilan Reseller/Garant profiliga ariza topshirishingiz mumkin",
        reply_markup=profiles_hub_kb(has_approved),
    )


@router.callback_query(F.data.startswith("prof_list:"))
async def list_profiles_by_role(callback: CallbackQuery, repo: Repository) -> None:
    role_type = callback.data.split(":", 1)[1]
    profiles = await repo.list_approved_profiles(role_type=role_type, limit=25)
    await callback.answer()
    if not callback.message:
        return

    if not profiles:
        await callback.message.answer(f"ℹ️ Hozircha tasdiqlangan <b>{role_badge(role_type)}</b>lar yo'q.")
        return

    lines = [f"<b>{role_badge(role_type)}lar ro'yxati:</b>\n"]
    for idx, p in enumerate(profiles, start=1):
        uname = f"@{esc(p['username'])}" if p.get("username") else f"<code>{p['tg_id']}</code>"
        lines.append(
            f"{idx}. <b>{esc(p['display_name'])}</b> ({uname}) — "
            f"<b>{p['trades_count']}+</b> savdo | <i>{esc(p['specialty'])}</i>"
        )
    await callback.message.answer("\n".join(lines), disable_web_page_preview=True)


@router.callback_query(F.data == "prof_mine")
async def view_my_profile(callback: CallbackQuery, repo: Repository) -> None:
    prof = await repo.get_profile_by_tg_id(callback.from_user.id)
    await callback.answer()
    if not callback.message:
        return

    if not prof:
        await callback.message.answer(
            "ℹ️ Sizda hali Reseller/Admin profili yo'q.\n"
            "Ariza topshirish uchun «📝 Reseller / Garant bo'lish» tugmasini bosing."
        )
        return

    if prof["status"] == "pending":
        await callback.message.answer("⏳ Sizning reseller arizangiz hozirda administratorlar ko'rib chiqishida.")
        return
    if prof["status"] == "rejected":
        reason = esc(prof.get("reject_reason") or "Ko'rsatilmagan")
        await callback.message.answer(
            f"❌ Oxirgi arizangiz rad etilgan.\n<b>Sabab:</b> {reason}\n\n"
            "Dalillarni to'ldirib qayta ariza topshirishingiz mumkin."
        )
        return

    await callback.message.answer(format_profile_text(prof), disable_web_page_preview=True)


@router.callback_query(F.data == "prof_apply")
async def start_reseller_apply(
    callback: CallbackQuery,
    state: FSMContext,
    repo: Repository,
    config: Config,
) -> None:
    prof = await repo.get_profile_by_tg_id(callback.from_user.id)
    if prof and prof["status"] == "approved":
        await callback.answer("Sizda allaqachon tasdiqlangan profil mavjud!", show_alert=True)
        return
    if prof and prof["status"] == "pending":
        await callback.answer("Sizning arizangiz ko'rib chiqilmoqda!", show_alert=True)
        return

    await state.clear()
    await state.set_state(ResellerApplyState.role_type)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            "📝 <b>Reseller / Garant profili uchun ariza</b>\n\n"
            f"⚠️ Talab: Kamida <b>{config.min_reseller_trades}+</b> savdoda ishtirok etganingizni "
            "dalillar (otzivlar, cheklar, skrinshotlar) bilan tasdiqlashingiz kerak.\n\n"
            "Qaysi maqomga ariza topshirmoqchisiz?",
            reply_markup=reseller_role_kb(),
        )


@router.callback_query(ResellerApplyState.role_type, F.data.startswith("res_role:"))
async def pick_reseller_role(callback: CallbackQuery, state: FSMContext) -> None:
    role_type = callback.data.split(":", 1)[1]
    await state.update_data(role_type=role_type, evidence=[])
    await state.set_state(ResellerApplyState.specialty)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            f"🏅 Maqom: <b>{role_badge(role_type)}</b>\n\n"
            "1️⃣ Faoliyat yo'nalishingizni yozing (masalan: <i>Telegram Stars, NFT, o'yin akkauntlari, kripto</i>):",
            reply_markup=cancel_keyboard(),
        )


@router.message(ResellerApplyState.specialty, not_command)
async def enter_specialty(message: Message, state: FSMContext, config: Config) -> None:
    spec = (message.text or "").strip()
    if len(spec) < 3:
        await message.answer("⚠️ Yo'nalishni aniqroq yozing.")
        return

    await state.update_data(specialty=spec[:150])
    await state.set_state(ResellerApplyState.claimed_trades)
    await message.answer(
        f"2️⃣ Hozirgacha o'tkazgan tasdiqlangan savdolaringiz sonini kiriting (kamida <code>{config.min_reseller_trades}</code>):",
        reply_markup=cancel_keyboard(),
    )


@router.message(ResellerApplyState.claimed_trades, not_command)
async def enter_claimed_trades(message: Message, state: FSMContext, config: Config) -> None:
    raw = (message.text or "").strip()
    if not raw.isdigit():
        await message.answer("⚠️ Faqat son kiriting (masalan: <code>65</code>).")
        return

    trades = int(raw)
    if trades < config.min_reseller_trades:
        await message.answer(
            f"❌ Reseller maqomini olish uchun kamida <b>{config.min_reseller_trades}</b> ta "
            "savdo bo'lishi shart. Savdo sonini to'g'ri kiriting yoki keyinroq ariza topshiring."
        )
        return

    await state.update_data(claimed_trades=trades)
    await state.set_state(ResellerApplyState.reviews_url)
    await message.answer(
        "3️⃣ Otzivlar (mijozlar izohlari) kanali yoki guruhi havolasini yuboring "
        "(yo'q bo'lsa «O'tkazib yuborish» ni bosing):",
        reply_markup=cancel_keyboard(allow_skip=True),
    )


@router.message(ResellerApplyState.reviews_url, not_command)
async def enter_reviews_url(message: Message, state: FSMContext) -> None:
    raw = (message.text or "").strip()
    reviews_url = None if raw == BTN_SKIP else raw[:200]
    await state.update_data(reviews_url=reviews_url)
    await state.set_state(ResellerApplyState.bio)
    await message.answer(
        "4️⃣ O'zingiz haqingizda qisqacha ma'lumot (tajriba, ish vaqti, to'lov usullari):",
        reply_markup=cancel_keyboard(allow_skip=True),
    )


@router.message(ResellerApplyState.bio, not_command)
async def enter_reseller_bio(message: Message, state: FSMContext) -> None:
    raw = (message.text or "").strip()
    bio = None if raw == BTN_SKIP else raw[:500]
    await state.update_data(bio=bio)
    await state.set_state(ResellerApplyState.evidence)
    await message.answer(
        "5️⃣ Endi 50+ savdoni tasdiqlovchi dalillarni yuklang (otzivlar skrinshotlari, "
        "savdo cheklari, fayl yoki arxiv — 1 tadan 10 tagacha).\n\n"
        "Yuklab bo'lgach <b>«✅ Tayyor, davom etish»</b> tugmasini bosing:",
        reply_markup=cancel_keyboard(allow_done=True),
    )


@router.message(ResellerApplyState.evidence, F.text.in_(all_btn_texts("btn_done")))
async def finish_reseller_evidence(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    evidence = data.get("evidence", [])
    if not evidence:
        await message.answer("⚠️ Kamida 1 ta tasdiqlovchi dalil (skrinshot/fayl) yuklang!")
        return

    await state.set_state(ResellerApplyState.confirm)
    summary = (
        "📋 <b>Reseller arizangizni tekshiring:</b>\n\n"
        f"🏅 <b>Maqom:</b> {role_badge(data['role_type'])}\n"
        f"💼 <b>Yo'nalish:</b> {esc(data['specialty'])}\n"
        f"📊 <b>Savdolar soni:</b> {data['claimed_trades']}+\n"
        f"💬 <b>Otzivlar:</b> {esc(data.get('reviews_url') or '—')}\n"
        f"📝 <b>Izoh:</b> {esc(data.get('bio') or '—')}\n"
        f"📎 <b>Dalillar:</b> {len(evidence)} ta fayl\n\n"
        "Adminlarga yuborishni tasdiqlaysizmi?"
    )
    await message.answer(summary, reply_markup=reseller_confirm_kb())


@router.message(ResellerApplyState.evidence, not_command)
async def collect_reseller_evidence(message: Message, state: FSMContext) -> None:
    item = extract_media_item(message)
    if not item or not message.from_user:
        await message.answer("⚠️ Rasm, video yoki hujjat yuboring, so'ngra «✅ Tayyor, davom etish» ni bosing.")
        return

    count = await append_fsm_media(state, message.from_user.id, item)
    if not message.media_group_id:
        await message.answer(f"📎 Dalil qabul qilindi ({count}/10). Yana yuklang yoki «✅ Tayyor, davom etish» ni bosing.")


@router.callback_query(ResellerApplyState.confirm, F.data == "res_submit")
async def submit_reseller_apply(
    callback: CallbackQuery,
    state: FSMContext,
    repo: Repository,
    config: Config,
    bot: Bot,
) -> None:
    data = await state.get_data()
    user = callback.from_user
    evidence_json = dump_evidence(data.get("evidence", []))

    profile_id = await repo.upsert_profile_application(
        tg_id=user.id,
        username=user.username,
        display_name=user.full_name,
        role_type=data["role_type"],
        specialty=data["specialty"],
        claimed_trades=data["claimed_trades"],
        reviews_url=data.get("reviews_url"),
        bio=data.get("bio"),
        evidence_json=evidence_json,
        status="pending",
    )

    await state.clear()
    await callback.answer("Ariza yuborildi!")

    is_admin = await repo.is_admin(user.id, config.super_admin_ids)
    if callback.message:
        await callback.message.answer(
            f"✅ <b>Arizangiz qabul qilindi (#{profile_id})!</b>\n"
            "Administratorlar 50+ savdo dalillaringizni tekshirgach profil faollashtiriladi.",
            reply_markup=main_menu_keyboard(is_admin),
        )

    if config.review_chat_ids:
        prof = await repo.get_profile(profile_id)
        if prof:
            text = (
                f"🆕 <b>RESELLER / GARANT ARIZASI #{profile_id}</b>\n"
                f"📊 <b>Talabgor aytgan savdolar:</b> {prof['claimed_trades']}+\n\n"
                + format_profile_text(prof)
            )
            for chat_id in config.review_chat_ids:
                await send_evidence_media(bot, chat_id, evidence_json)
                await bot.send_message(
                    chat_id=chat_id,
                    text=text,
                    reply_markup=admin_profile_review_kb(profile_id),
                    disable_web_page_preview=True,
                )


# ------------------------------------------------------------------
# Tasdiqlangan Resellerlar uchun yangi savdo qo'shish
# ------------------------------------------------------------------
@router.callback_query(F.data == "prof_add_trade")
async def start_add_trade(callback: CallbackQuery, state: FSMContext, repo: Repository) -> None:
    prof = await repo.get_profile_by_tg_id(callback.from_user.id)
    if not prof or prof["status"] != "approved":
        await callback.answer("Bu funksiya faqat tasdiqlangan Reseller/Garantlar uchun!", show_alert=True)
        return

    await state.clear()
    await state.set_state(TradeLogState.trades_count)
    await state.update_data(profile_id=prof["id"], evidence=[])
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            "➕ <b>Yangi tasdiqlangan savdolar qo'shish</b>\n\n"
            "Nechta yangi yakunlangan savdo qo'shmoqchisiz? (Masalan: <code>10</code>)",
            reply_markup=cancel_keyboard(),
        )


@router.message(TradeLogState.trades_count, not_command)
async def enter_trade_count(message: Message, state: FSMContext) -> None:
    raw = (message.text or "").strip()
    if not raw.isdigit() or int(raw) < 1 or int(raw) > 500:
        await message.answer("⚠️ 1 dan 500 gacha bo'lgan butun son kiriting.")
        return

    await state.update_data(trades_added=int(raw))
    await state.set_state(TradeLogState.note)
    await message.answer(
        "📝 Qisqacha izoh yozing (yoki «O'tkazib yuborish» ni bosing):",
        reply_markup=cancel_keyboard(allow_skip=True),
    )


@router.message(TradeLogState.note, not_command)
async def enter_trade_note(message: Message, state: FSMContext) -> None:
    raw = (message.text or "").strip()
    note = None if raw == BTN_SKIP else raw[:300]
    await state.update_data(note=note)
    await state.set_state(TradeLogState.evidence)
    await message.answer(
        "📎 Yangi savdolarni tasdiqlovchi skrinshot/cheklarni yuklang, so'ngra «✅ Tayyor, davom etish» ni bosing:",
        reply_markup=cancel_keyboard(allow_done=True),
    )


@router.message(TradeLogState.evidence, F.text.in_(all_btn_texts("btn_done")))
async def submit_trade_log(
    message: Message,
    state: FSMContext,
    repo: Repository,
    config: Config,
    bot: Bot,
) -> None:
    data = await state.get_data()
    evidence = data.get("evidence", [])
    if not evidence:
        await message.answer("⚠️ Kamida 1 ta dalil yuklang!")
        return

    user = message.from_user
    if not user:
        return
    evidence_json = dump_evidence(evidence)
    log_id = await repo.create_trade_log(
        profile_id=data["profile_id"],
        tg_id=user.id,
        trades_added=data["trades_added"],
        note=data.get("note"),
        evidence_json=evidence_json,
    )
    await state.clear()
    is_admin = await repo.is_admin(user.id, config.super_admin_ids)
    await message.answer(
        f"✅ Savdo hisobotingiz (#{log_id}) adminlarga yuborildi. Tasdiqlangach reytingingizga qo'shiladi!",
        reply_markup=main_menu_keyboard(is_admin),
    )

    if config.review_chat_ids:
        uname = f"@{esc(user.username)}" if user.username else f"<code>{user.id}</code>"
        text = (
            f"📈 <b>SAVDO QO'SHISH SO'ROVI #{log_id}</b>\n"
            f"👤 <b>Reseller:</b> {esc(user.full_name)} ({uname})\n"
            f"➕ <b>Qo'shiladigan savdolar:</b> +{data['trades_added']}\n"
            f"📝 <b>Izoh:</b> {esc(data.get('note') or '—')}"
        )
        for chat_id in config.review_chat_ids:
            await send_evidence_media(bot, chat_id, evidence_json)
            await bot.send_message(
                chat_id=chat_id,
                text=text,
                reply_markup=admin_trade_review_kb(log_id),
            )


@router.message(TradeLogState.evidence, not_command)
async def collect_trade_evidence(message: Message, state: FSMContext) -> None:
    item = extract_media_item(message)
    if not item or not message.from_user:
        await message.answer("⚠️ Rasm, video yoki hujjat yuboring, so'ngra «✅ Tayyor, davom etish» ni bosing.")
        return

    count = await append_fsm_media(state, message.from_user.id, item)
    if not message.media_group_id:
        await message.answer(f"📎 Dalil qo'shildi ({count}/10). Yana yuklang yoki «✅ Tayyor, davom etish» ni bosing.")
