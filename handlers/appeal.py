from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from config import Config
from database.queries import Repository
from keyboards.inline import admin_appeal_review_kb, appeal_confirm_kb
from keyboards.reply import BTN_APPEAL, BTN_DONE, cancel_keyboard, main_menu_keyboard
from utils.i18n import all_btn_texts
from services.publisher import send_evidence_media
from services.scheduler import send_report_to_all_admins
from states.forms import AppealState
from utils.helpers import dump_evidence, esc, not_command, parse_search_query
from utils.media import append_fsm_media, extract_media_item

router = Router(name="appeal")


@router.message(Command("appeal"))
@router.message(F.text.in_(all_btn_texts("btn_appeal")))
async def start_appeal(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(AppealState.blacklist_id)
    await message.answer(
        "⚖️ <b>Apellyatsiya (Qora ro'yxatdan chiqish / Holatni yangilash)</b>\n\n"
        "Qora ro'yxatdagi yozuv raqamini (masalan <code>104</code> yoki <code>#104</code>) "
        "yoki o'sha shaxsning <code>@username</code> ini yuboring:",
        reply_markup=cancel_keyboard(),
    )


@router.message(AppealState.blacklist_id, not_command)
async def enter_appeal_target(message: Message, state: FSMContext, repo: Repository) -> None:
    raw = (message.text or "").strip()
    if not raw:
        await message.answer("⚠️ Yozuv ID raqami yoki @username kiriting.")
        return

    entry = None
    cleaned_id = raw.lstrip("#").strip()
    if cleaned_id.isdigit():
        entry = await repo.get_blacklist_entry(int(cleaned_id))
        if entry and entry["status"] not in {"approved", "resolved"}:
            entry = None

    if entry is None:
        parsed = parse_search_query(raw)
        matches = await repo.search_blacklist(
            tg_id=parsed["tg_id"],  # type: ignore[arg-type]
            username=parsed["username"],  # type: ignore[arg-type]
            digits=parsed["digits"],  # type: ignore[arg-type]
            raw=raw,
        )
        entry = matches[0] if matches else None

    if entry is None:
        await message.answer(
            "❌ Bunday yozuv qora ro'yxatda topilmadi.\n"
            "Aniq yozuv raqamini (masalan `#12`) yoki `@username` ni kiriting:"
        )
        return

    await state.update_data(blacklist_id=entry["id"], evidence=[])
    await state.set_state(AppealState.reason)
    ident = f"@{esc(entry['target_username'])}" if entry.get("target_username") else f"ID {entry.get('target_tg_id')}"
    await message.answer(
        f"✅ Topildi: <b>Qora ro'yxat #{entry['id']}</b> ({ident})\n\n"
        "1️⃣ Muammo qanday hal qilinganini yoki nega yozuv qayta ko'rib chiqilishi kerakligini yozing:",
        reply_markup=cancel_keyboard(),
    )


@router.message(AppealState.reason, not_command)
async def enter_appeal_reason(message: Message, state: FSMContext) -> None:
    reason = (message.text or "").strip()
    if len(reason) < 10:
        await message.answer("⚠️ Iltimos, sababni kamida 10 ta belgida batafsilroq yozing.")
        return

    await state.update_data(reason=reason[:1500])
    await state.set_state(AppealState.evidence)
    await message.answer(
        "2️⃣ Kelishuv yoki pul qaytarilganini tasdiqlovchi dalillarni yuboring "
        "(chek, da'vogar roziligi skrinshoti).\n\n"
        "Yuklab bo'lgach <b>«✅ Tayyor, davom etish»</b> tugmasini bosing:",
        reply_markup=cancel_keyboard(allow_done=True),
    )


@router.message(AppealState.evidence, F.text.in_(all_btn_texts("btn_done")))
async def finish_appeal_evidence(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    evidence = data.get("evidence", [])
    if not evidence:
        await message.answer("⚠️ Kamida 1 ta dalil (skrinshot/chek) yuklang!")
        return

    await state.set_state(AppealState.confirm)
    await message.answer(
        "📋 <b>Apellyatsiya ma'lumotlari:</b>\n\n"
        f"📌 <b>Yozuv raqami:</b> #{data['blacklist_id']}\n"
        f"📝 <b>Izoh:</b> {esc(data['reason'])}\n"
        f"📎 <b>Dalillar:</b> {len(evidence)} ta fayl\n\n"
        "Adminlarga yuborishni tasdiqlaysizmi?",
        reply_markup=appeal_confirm_kb(),
    )


@router.message(AppealState.evidence, not_command)
async def collect_appeal_evidence(message: Message, state: FSMContext) -> None:
    item = extract_media_item(message)
    if not item or not message.from_user:
        await message.answer("⚠️ Rasm, video yoki hujjat yuboring, so'ngra «✅ Tayyor, davom etish» ni bosing.")
        return

    count = await append_fsm_media(state, message.from_user.id, item)
    if not message.media_group_id:
        await message.answer(f"📎 Dalil qo'shildi ({count}/10). Yana yuklang yoki «✅ Tayyor, davom etish» ni bosing.")


@router.callback_query(AppealState.confirm, F.data == "app_submit")
async def submit_appeal(
    callback: CallbackQuery,
    state: FSMContext,
    repo: Repository,
    config: Config,
    bot: Bot,
) -> None:
    data = await state.get_data()
    user = callback.from_user
    evidence_json = dump_evidence(data.get("evidence", []))
    appeal_id = await repo.create_appeal(
        blacklist_id=data["blacklist_id"],
        applicant_id=user.id,
        reason=data["reason"],
        evidence_json=evidence_json,
    )

    await state.clear()
    await callback.answer("Apellyatsiya yuborildi!")

    is_admin = await repo.is_admin(user.id, config.super_admin_ids)
    if callback.message:
        await callback.message.answer(
            f"✅ <b>Apellyatsiyangiz qabul qilindi (#{appeal_id}).</b>\n"
            "Administratorlar ko'rib chiqqach sizga javob yuboriladi.",
            reply_markup=main_menu_keyboard(is_admin),
        )

    entry = await repo.get_blacklist_entry(data["blacklist_id"])
    uname = f"@{esc(user.username)}" if user.username else f"<code>{user.id}</code>"
    target_uname = f"@{esc(entry['target_username'])}" if entry and entry.get("target_username") else "—"
    appeal_text = (
        f"⚖️ <b>YANGI APELLYATSIYA #{appeal_id}</b>\n"
        f"📌 <b>Qora ro'yxat yozuvi:</b> #{data['blacklist_id']} ({target_uname})\n"
        f"👤 <b>Ariza beruvchi:</b> {uname} (<code>{user.id}</code>)\n"
        f"📝 <b>Sabab / Izoh:</b> {esc(data['reason'])}"
    )
    await send_report_to_all_admins(bot, repo, config, appeal_text, reply_markup=admin_appeal_review_kb(appeal_id))
    if config.review_chat_ids:
        text = appeal_text
        for chat_id in config.review_chat_ids:
            await send_evidence_media(bot, chat_id, evidence_json)
            await bot.send_message(
                chat_id=chat_id,
                text=text,
                reply_markup=admin_appeal_review_kb(appeal_id),
            )
