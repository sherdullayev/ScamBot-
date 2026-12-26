from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from config import Config
from database.queries import Repository
from keyboards.inline import admin_report_review_kb, report_action_kb, report_category_kb, report_confirm_kb
from keyboards.reply import BTN_DONE, BTN_REPORT, BTN_SKIP, cancel_keyboard, main_menu_keyboard
from utils.i18n import DEFAULT_LANG, all_btn_texts, t
from services.publisher import format_blacklist_text, send_evidence_media
from services.scheduler import send_report_to_all_admins
from states.forms import ReportState
from utils.helpers import (
    category_badge,
    dump_evidence,
    esc,
    format_card_display,
    format_phone_display,
    normalize_digits,
    normalize_username,
    not_command,
    parse_search_query,
)
from utils.media import append_fsm_media, extract_media_item

router = Router(name="report")


@router.message(Command("report"))
@router.message(F.text.in_(all_btn_texts("btn_report")))
async def start_report(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(ReportState.category)
    await message.answer(
        "🚨 <b>Qora ro'yxatga shikoyat yuborish</b>\n\n"
        "Avval shikoyat toifasini tanlang:",
        reply_markup=report_category_kb(),
    )


@router.callback_query(ReportState.category, F.data.startswith("rep_cat:"))
async def pick_category(callback: CallbackQuery, state: FSMContext, repo: Repository) -> None:
    category = callback.data.split(":", 1)[1]
    await state.update_data(category=category, evidence=[])
    lang = await repo.get_setting(f"lang:{callback.from_user.id}", DEFAULT_LANG)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            t(lang, "rep_opt_prompt"),
            reply_markup=report_action_kb(t(lang, "rep_opt_post"), t(lang, "rep_opt_help")),
        )


@router.callback_query(ReportState.category, F.data.startswith("rep_act:"))
async def pick_report_action(callback: CallbackQuery, state: FSMContext, repo: Repository) -> None:
    act = callback.data.split(":", 1)[1]
    data = await state.get_data()
    category = data.get("category", "scam")
    lang = await repo.get_setting(f"lang:{callback.from_user.id}", DEFAULT_LANG)
    action_label = t(lang, "rep_opt_post") if act == "post" else t(lang, "rep_opt_help")
    await state.update_data(report_action=action_label)
    await state.set_state(ReportState.target_identity)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            f"📌 Toifa: <b>{category_badge(category)}</b>\n"
            f"⚡️ Tanlov: <b>{action_label}</b>\n\n"
            "1️⃣ Gumondorning <code>@username</code>, Telegram <code>ID</code> sini yuboring "
            "yoki uning xabarini shu yerga <b>Forward</b> qiling:",
            reply_markup=cancel_keyboard(),
        )


@router.message(ReportState.target_identity, not_command)
async def enter_target_identity(message: Message, state: FSMContext) -> None:
    target_tg_id: int | None = None
    target_username: str | None = None
    target_name: str | None = None

    if message.forward_from:
        target_tg_id = message.forward_from.id
        target_username = normalize_username(message.forward_from.username)
        target_name = message.forward_from.full_name
    else:
        raw = (message.text or "").strip()
        if not raw:
            await message.answer("⚠️ Gumondorning @username yoki Telegram ID sini kiriting.")
            return
        parsed = parse_search_query(raw)
        target_tg_id = parsed["tg_id"]  # type: ignore[assignment]
        target_username = parsed["username"]  # type: ignore[assignment]
        if not target_tg_id and not target_username:
            await message.answer(
                "⚠️ To'g'ri <code>@username</code> (kamida 3 ta belgi) yoki raqamli Telegram <code>ID</code> kiriting."
            )
            return

    await state.update_data(
        target_tg_id=target_tg_id,
        target_username=target_username,
        target_name=target_name,
    )
    await state.set_state(ReportState.phone)
    await message.answer(
        "2️⃣ Gumondorning telefon raqamini kiriting (masalan <code>+998901234567</code>).\n"
        "Agar noma'lum bo'lsa, <b>«O'tkazib yuborish»</b> tugmasini bosing:",
        reply_markup=cancel_keyboard(allow_skip=True),
    )


@router.message(ReportState.phone, not_command)
async def enter_phone(message: Message, state: FSMContext) -> None:
    raw = (message.text or "").strip()
    phone = None if raw == BTN_SKIP else normalize_digits(raw)
    if raw != BTN_SKIP and not phone:
        await message.answer("⚠️ Telefon raqami noto'g'ri ko'rinadi. Qayta kiriting yoki o'tkazib yuboring.")
        return

    await state.update_data(phone=phone)
    await state.set_state(ReportState.card)
    await message.answer(
        "3️⃣ Gumondorning bank karta raqamini kiriting (masalan <code>9860123456789012</code>).\n"
        "Agar yo'q bo'lsa, <b>«O'tkazib yuborish»</b> tugmasini bosing:",
        reply_markup=cancel_keyboard(allow_skip=True),
    )


@router.message(ReportState.card, not_command)
async def enter_card(message: Message, state: FSMContext) -> None:
    raw = (message.text or "").strip()
    card = None if raw == BTN_SKIP else normalize_digits(raw)
    if raw != BTN_SKIP and (not card or len(card) < 12):
        await message.answer("⚠️ Karta raqami kamida 12 ta raqamdan iborat bo'lishi kerak (yoki o'tkazib yuboring).")
        return

    await state.update_data(card=card)
    await state.set_state(ReportState.amount)
    await message.answer(
        "4️⃣ Yetkazilgan zarar summasini kiriting (masalan: <code>350 000 so'm</code> yoki <code>40$</code>):",
        reply_markup=cancel_keyboard(allow_skip=True),
    )


@router.message(ReportState.amount, not_command)
async def enter_amount(message: Message, state: FSMContext) -> None:
    raw = (message.text or "").strip()
    amount = "Ko'rsatilmagan" if raw == BTN_SKIP else raw[:80]
    await state.update_data(amount=amount)
    await state.set_state(ReportState.description)
    await message.answer(
        "5️⃣ Holatni qisqacha va aniq tushuntirib yozing (qanday savdo bo'lgan, nima yuz bergan):",
        reply_markup=cancel_keyboard(),
    )


@router.message(ReportState.description, not_command)
async def enter_description(message: Message, state: FSMContext) -> None:
    desc = (message.text or "").strip()
    if len(desc) < 10:
        await message.answer("⚠️ Tavsif kamida 10 ta belgidan iborat bo'lishi kerak.")
        return

    await state.update_data(description=desc[:1500])
    await state.set_state(ReportState.evidence)
    await message.answer(
        "6️⃣ Endi dalillarni yuboring (skrinshotlar, to'lov cheki, video yoki fayl — 1 tadan 10 tagacha).\n\n"
        "Barcha dalillarni yuklab bo'lgach, <b>«✅ Tayyor, davom etish»</b> tugmasini bosing:",
        reply_markup=cancel_keyboard(allow_done=True),
    )


@router.message(ReportState.evidence, F.text.in_(all_btn_texts("btn_done")))
async def finish_evidence(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    evidence = data.get("evidence", [])
    if not evidence:
        await message.answer("⚠️ Kamida 1 ta dalil (rasm, video yoki chek) yuklashingiz shart!")
        return

    await state.set_state(ReportState.confirm)
    uname = f"@{esc(data['target_username'])}" if data.get("target_username") else "Yo'q"
    tg_id = data.get("target_tg_id") or "Noma'lum"
    phone_disp = format_phone_display(data.get("phone"), mask=True) if data.get("phone") else "—"
    card_disp = format_card_display(data.get("card"), mask=True) if data.get("card") else "—"
    summary = (
        "📋 <b>Shikoyat ma'lumotlarini tekshiring:</b>\n\n"
        f"📌 <b>Toifa:</b> {category_badge(data['category'])}\n"
        f"👤 <b>Username:</b> {uname}\n"
        f"🆔 <b>Telegram ID:</b> <code>{tg_id}</code>\n"
        f"📱 <b>Telefon:</b> <code>{phone_disp}</code>\n"
        f"💳 <b>Karta:</b> <code>{card_disp}</code>\n"
        f"💸 <b>Zarar:</b> {esc(data.get('amount'))}\n"
        f"📝 <b>Tavsif:</b> {esc(data['description'])}\n"
        f"📎 <b>Dalillar soni:</b> {len(evidence)} ta fayl\n\n"
        "Hammasi to'g'ri bo'lsa, adminlarga yuboring:"
    )
    await message.answer(summary, reply_markup=report_confirm_kb())


@router.message(ReportState.evidence, not_command)
async def collect_evidence(message: Message, state: FSMContext) -> None:
    item = extract_media_item(message)
    if not item or not message.from_user:
        await message.answer("⚠️ Rasm, video yoki hujjat yuboring, so'ngra «✅ Tayyor, davom etish» tugmasini bosing.")
        return

    count = await append_fsm_media(state, message.from_user.id, item)
    if not message.media_group_id:
        await message.answer(f"📎 Dalil qabul qilindi ({count}/10). Yana yuklang yoki «✅ Tayyor, davom etish» ni bosing.")


@router.callback_query(ReportState.confirm, F.data == "rep_submit")
async def submit_report(
    callback: CallbackQuery,
    state: FSMContext,
    repo: Repository,
    config: Config,
    bot: Bot,
) -> None:
    data = await state.get_data()
    user = callback.from_user
    evidence_json = dump_evidence(data.get("evidence", []))

    entry_id = await repo.create_blacklist_entry(
        target_tg_id=data.get("target_tg_id"),
        target_username=data.get("target_username"),
        target_name=data.get("target_name"),
        phone=data.get("phone"),
        card=data.get("card"),
        category=data["category"],
        amount=data.get("amount"),
        description=data["description"],
        evidence_json=evidence_json,
        reporter_id=user.id,
        status="pending",
    )

    entry = await repo.get_blacklist_entry(entry_id)
    prior_matches = await repo.count_prior_blacklist_matches(
        exclude_id=entry_id,
        target_tg_id=data.get("target_tg_id"),
        target_username=data.get("target_username"),
        phone=data.get("phone"),
        card=data.get("card"),
    )

    await state.clear()
    await callback.answer("Ariza yuborildi!")

    is_admin = await repo.is_admin(user.id, config.super_admin_ids)
    if callback.message:
        await callback.message.answer(
            f"✅ <b>Shikoyatingiz qabul qilindi! (Ariza #{entry_id})</b>\n\n"
            "Administratorlar dalillarni tekshirib tasdiqlagandan so'ng "
            "botdagi <b>«📋 Qora ro'yxat»</b> bazasiga joylanadi. Natija haqida sizga xabar beramiz.",
            reply_markup=main_menu_keyboard(is_admin),
        )

    if entry:
        reporter_label = f"@{esc(user.username)}" if user.username else f"<a href='tg://user?id={user.id}'>{esc(user.full_name)}</a>"
        action_line = f"⚡️ <b>Tanlov:</b> {esc(data.get('report_action', '—'))}\n" if data.get("report_action") else ""
        repeat_banner = (
            f"🔥 <b>TAKRORIY SCAMER!</b> (Bazadagi avvalgi shikoyatlar: <b>{prior_matches}</b> ta)\n"
            if prior_matches >= 1
            else ""
        )
        admin_text = (
            repeat_banner
            + f"🆕 <b>YANGI SHIKOYAT ARIZASI #{entry_id}</b>\n"
            + f"📨 <b>Yuboruvchi:</b> {reporter_label} (<code>{user.id}</code>)\n"
            + action_line + "\n"
            + format_blacklist_text(entry, config, prior_matches=prior_matches)
        )
        await send_report_to_all_admins(bot, repo, config, admin_text, reply_markup=admin_report_review_kb(entry_id))
    if config.review_chat_ids and entry:
        for chat_id in config.review_chat_ids:
            await send_evidence_media(bot, chat_id, evidence_json)
            await bot.send_message(
                chat_id=chat_id,
                text=admin_text,
                reply_markup=admin_report_review_kb(entry_id),
                disable_web_page_preview=True,
            )
