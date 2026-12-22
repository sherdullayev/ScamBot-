import logging
from typing import Any
from aiogram import Bot
from aiogram.exceptions import TelegramAPIError
from aiogram.types import (
    InputMediaDocument,
    InputMediaPhoto,
    InputMediaVideo,
    Message,
)

from config import Config
from utils.helpers import (
    category_badge,
    esc,
    format_card_display,
    format_phone_display,
    parse_evidence,
    role_badge,
)

logger = logging.getLogger(__name__)


async def send_evidence_media(
    bot: Bot,
    chat_id: int | str,
    evidence_json: str | None,
    caption: str | None = None,
) -> list[Message]:
    """Dalillarni (rasm/video va hujjatlarni alohida media guruhlarda) yuboradi."""
    items = parse_evidence(evidence_json)[:10]
    if not items:
        return []

    visual_media: list[InputMediaPhoto | InputMediaVideo] = []
    doc_media: list[InputMediaDocument] = []

    for item in items:
        ftype = item.get("type")
        fid = item.get("file_id")
        if not fid:
            continue
        if ftype == "photo":
            visual_media.append(InputMediaPhoto(media=fid))
        elif ftype == "video":
            visual_media.append(InputMediaVideo(media=fid))
        elif ftype == "document":
            doc_media.append(InputMediaDocument(media=fid))

    sent: list[Message] = []
    if visual_media:
        if caption:
            visual_media[0].caption = caption[:1024]
            visual_media[0].parse_mode = "HTML"
        try:
            sent.extend(await bot.send_media_group(chat_id=chat_id, media=visual_media))
        except TelegramAPIError as exc:
            logger.warning("Visual media group yuborilmadi: %s", exc)

    if doc_media:
        if caption and not visual_media:
            doc_media[0].caption = caption[:1024]
            doc_media[0].parse_mode = "HTML"
        try:
            sent.extend(await bot.send_media_group(chat_id=chat_id, media=doc_media))
        except TelegramAPIError as exc:
            logger.warning("Document media group yuborilmadi: %s", exc)

    return sent


def format_blacklist_text(
    entry: dict[str, Any],
    config: Config | None = None,
    *,
    prior_matches: int = 0,
    **_: Any,
) -> str:
    # Karta va telefon raqamlari hech qachon to'liq ko'rsatilmaydi
    uname = f"@{esc(entry['target_username'])}" if entry.get("target_username") else "Yo'q"
    tg_id = f"<code>{entry['target_tg_id']}</code>" if entry.get("target_tg_id") else "Noma'lum"
    phone = format_phone_display(entry.get("phone"), mask=True)
    card = format_card_display(entry.get("card"), mask=True)
    amount = esc(entry.get("amount") or "Ko'rsatilmagan")

    status_line = ""
    if entry.get("status") == "resolved":
        status_line = "\n✅ <b>Holati:</b> Muammo hal qilingan (#halqilindi)"
    elif entry.get("status") == "approved":
        status_line = "\n⛔ <b>Holati:</b> Qora ro'yxatda faol"

    tag = "#scam" if entry.get("category") == "scam" else "#muammoli"
    warning = (
        f"\n⚠️ <b>Diqqat:</b> Bazada avval ham <b>{prior_matches}</b> marta uchragan!"
        if prior_matches > 0
        else ""
    )

    return (
        f"🚨 <b>QORA RO'YXAT #{entry['id']}</b> | {tag}\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"📌 <b>Toifa:</b> {category_badge(entry['category'])}\n"
        f"👤 <b>Username:</b> {uname}\n"
        f"🆔 <b>Telegram ID:</b> {tg_id}\n"
        f"📱 <b>Telefon:</b> <code>{phone}</code>\n"
        f"💳 <b>Karta:</b> <code>{card}</code>\n"
        f"💸 <b>Zarar summasi:</b> {amount}\n"
        f"📝 <b>Tavsif:</b> {esc(entry['description'])}"
        f"{status_line}"
        f"{warning}\n"
        f"📅 <b>Sana:</b> {esc(entry.get('created_at', ''))}\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🛡 @uzscambase"
    )


def format_profile_text(profile: dict[str, Any], *, for_channel: bool = False) -> str:
    uname = f"@{esc(profile['username'])}" if profile.get("username") else "Username yo'q"
    reviews = esc(profile.get("reviews_url") or "Ko'rsatilmagan")
    bio = esc(profile.get("bio") or "—")
    header = "🛡 <b>TASDIQLANGAN PROFIL</b> #reseller" if for_channel else f"🛡 <b>PROFIL #{profile['id']}</b>"

    return (
        f"{header}\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🏅 <b>Maqom:</b> {role_badge(profile['role_type'])}\n"
        f"👤 <b>Ism / Nik:</b> {esc(profile['display_name'])}\n"
        f"🔗 <b>Username:</b> {uname}\n"
        f"🆔 <b>Telegram ID:</b> <code>{profile['tg_id']}</code>\n"
        f"💼 <b>Yo'nalish:</b> {esc(profile['specialty'])}\n"
        f"📊 <b>Tasdiqlangan savdolar:</b> <b>{profile['trades_count']}+</b>\n"
        f"💬 <b>Otzivlar:</b> {reviews}\n"
        f"📝 <b>Izoh:</b> {bio}\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🛡 @uzscambase"
    )


async def publish_profile_to_channel(
    bot: Bot,
    config: Config,
    profile: dict[str, Any],
) -> int | None:
    if not config.publish_reseller_to_channel:
        return None
    text = format_profile_text(profile, for_channel=True)
    try:
        msg = await bot.send_message(
            chat_id=config.channel_id,
            text=text,
            disable_web_page_preview=True,
        )
        return msg.message_id
    except TelegramAPIError as exc:
        logger.error("Kanalga reseller postini chiqarishda xatolik: %s", exc)
        return None


async def publish_nomination_winner(
    bot: Bot,
    config: Config,
    nomination: dict[str, Any],
    winner: dict[str, Any] | None,
) -> None:
    period_label = "Oy nominatsiyasi" if nomination["period_type"] == "monthly" else "Yil nominatsiyasi"
    if winner:
        uname = f"@{esc(winner['username'])}" if winner.get("username") else f"<code>{winner['tg_id']}</code>"
        winner_block = (
            f"🏆 <b>G'olib:</b> {esc(winner['display_name'])} ({uname})\n"
            f"🗳 <b>To'plangan ovozlar:</b> {winner['vote_count']}\n"
            f"📊 <b>Tasdiqlangan savdolar:</b> {winner['trades_count']}+"
        )
    else:
        winner_block = "Nomzodlar bo'lmagan."

    text = (
        f"🎉 <b>NOMINATSIYA YAKUNLANDI!</b> #nominatsiya\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🏅 <b>Yo'nalish:</b> {period_label}\n"
        f"📌 <b>Nomi:</b> {esc(nomination['title'])}\n"
        f"{winner_block}\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🛡 @uzscambase"
    )
    try:
        await bot.send_message(chat_id=config.channel_id, text=text, disable_web_page_preview=True)
    except TelegramAPIError as exc:
        logger.error("Nominatsiya g'olibini kanalga chiqarishda xatolik: %s", exc)
