from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from config import Config
from database.queries import Repository
from keyboards.reply import BTN_CANCEL, BTN_HELP, main_menu_keyboard
from middlewares.subscription import build_subscribe_keyboard, is_user_subscribed
from services.publisher import format_blacklist_text, format_profile_text, send_evidence_media
from states.forms import ReportState
from keyboards.inline import report_category_kb

router = Router(name="start")


async def send_welcome(message: Message, repo: Repository, config: Config) -> None:
    user = message.from_user
    is_admin = bool(user and await repo.is_admin(user.id, config.super_admin_ids))
    stats = await repo.get_stats()
    text = (
        "🛡 <b>@uzscambase — Rasmiy Tekshiruv va Qora Ro'yxat Boti</b>\n\n"
        "Bu bot orqali siz:\n"
        "• 🔍 Savdodan oldin shaxsni (ID, @username, karta, telefon) tekshirishingiz\n"
        "• 📋 Botning o'zida Qora ro'yxatni jonli ko'rib borishingiz\n"
        "• 🚨 Firibgar yoki muammoli shaxslar ustidan dalillar bilan shikoyat yuborishingiz\n"
        "• 🛡 50+ savdo bilan tasdiqlangan Reseller/Garant profili olishingiz\n"
        "• 🏆 Oy va yil nominatsiyalarida ovoz berishingiz\n"
        "• ⚖️ Qora ro'yxat bo'yicha apellyatsiya topshirishingiz mumkin.\n\n"
        f"📊 <b>Baza holati:</b> {stats['blacklist_approved']} ta qora ro'yxat | "
        f"{stats['profiles_approved']} ta tasdiqlangan profil\n\n"
        "Kerakli bo'limni tanlang 👇"
    )
    await message.answer(text, reply_markup=main_menu_keyboard(is_admin))


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, repo: Repository, config: Config, bot: Bot) -> None:
    await state.clear()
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
            await message.answer("ℹ️ Ushbu yozuv topilmadi yoki bazadan o'chirilgan.")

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
        await message.answer("🚨 <b>Shikoyat toifasini tanlang:</b>", reply_markup=report_category_kb())
        return

    await send_welcome(message, repo, config)


@router.callback_query(F.data == "check_subscription")
async def cb_check_subscription(callback: CallbackQuery, repo: Repository, config: Config, bot: Bot) -> None:
    user = callback.from_user
    subscribed = await is_user_subscribed(bot, config.channel_id, user.id)
    if not subscribed:
        await callback.answer("❌ Hali kanalga obuna bo'lmagansiz!", show_alert=True)
        if callback.message:
            await callback.message.edit_reply_markup(reply_markup=build_subscribe_keyboard(config.channel_url))
        return

    await callback.answer("✅ Obuna tasdiqlandi!")
    if callback.message:
        await callback.message.delete()
        is_admin = await repo.is_admin(user.id, config.super_admin_ids)
        await callback.message.answer(
            "✅ Obunangiz tasdiqlandi! Endi botning barcha imkoniyatlaridan foydalanishingiz mumkin.",
            reply_markup=main_menu_keyboard(is_admin),
        )


@router.message(Command("cancel"))
@router.message(F.text == BTN_CANCEL)
async def msg_cancel(message: Message, state: FSMContext, repo: Repository, config: Config) -> None:
    await state.clear()
    is_admin = bool(message.from_user and await repo.is_admin(message.from_user.id, config.super_admin_ids))
    await message.answer("❌ Jarayon bekor qilindi.", reply_markup=main_menu_keyboard(is_admin))


@router.callback_query(F.data == "fsm_cancel")
async def cb_cancel(callback: CallbackQuery, state: FSMContext, repo: Repository, config: Config) -> None:
    await state.clear()
    await callback.answer("Bekor qilindi")
    is_admin = await repo.is_admin(callback.from_user.id, config.super_admin_ids)
    if callback.message:
        await callback.message.answer("❌ Jarayon bekor qilindi.", reply_markup=main_menu_keyboard(is_admin))


@router.message(Command("myid"))
async def cmd_myid(message: Message) -> None:
    uid = message.from_user.id if message.from_user else "Noma'lum"
    cid = message.chat.id
    await message.answer(
        f"🆔 <b>Sizning Telegram ID:</b> <code>{uid}</code>\n"
        f"💬 <b>Ushbu chat/guruh ID:</b> <code>{cid}</code>"
    )


@router.message(Command("help"))
@router.message(F.text == BTN_HELP)
async def msg_help(message: Message, state: FSMContext, config: Config) -> None:
    await state.clear()
    text = (
        "ℹ️ <b>@uzscambase Qoidalari va Yordam</b>\n\n"
        "1️⃣ <b>Tekshiruv va Qora ro'yxat:</b> Qora ro'yxat kanalga emas, to'g'ridan-to'g'ri bot interfeysiga joylanadi. "
        "Xavfsizlik uchun karta va telefon raqamlari yashirilgan (maskalangan) holda ko'rsatiladi, lekin qidiruvda to'liq raqam bo'yicha ham topiladi.\n"
        "2️⃣ <b>Shikoyat yuborish:</b> Faqat haqiqiy dalillar (to'lov cheki, yozishma skrinshotlari) "
        "bilan ariza yuboring. Soxta tuhmat yuborganlar bloklanadi!\n"
        f"3️⃣ <b>Reseller profili:</b> Tasdiqlangan Reseller/Garant maqomini olish uchun "
        f"kamida <b>{config.min_reseller_trades}+</b> savdo dalillarini taqdim etish zarur.\n"
        "4️⃣ <b>Apellyatsiya:</b> Agar qora ro'yxatdagi muammo hal qilingan bo'lsa, "
        "kelishuv dalillari bilan apellyatsiya yuboring — administratorlar statusni yangilaydi.\n"
        "5️⃣ <b>Inline qidiruv:</b> Istalgan chatda <code>@bot_username @username</code> yozib tezkor tekshirishingiz mumkin.\n\n"
        f"📢 Rasmiy kanal: {config.channel_url}"
    )
    await message.answer(text, disable_web_page_preview=True)
