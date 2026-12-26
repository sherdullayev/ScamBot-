import logging
from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware, Bot
from aiogram.enums import ChatMemberStatus, ChatType
from aiogram.exceptions import TelegramAPIError
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message, TelegramObject

from config import Config
from database.queries import Repository
from services.referrals import get_required_channels

logger = logging.getLogger(__name__)


async def is_user_subscribed(bot: Bot, channel_id: str | int, user_id: int) -> bool:
    # Normalize chat_id (strip whitespace, handle t.me/ links if accidentally stored)
    if isinstance(channel_id, str):
        cid = channel_id.strip()
        if cid.startswith("https://t.me/") or cid.startswith("http://t.me/"):
            slug = cid.rstrip("/").split("/")[-1]
            if not slug.startswith("+"):
                channel_id = f"@{slug}"
        elif cid.lstrip("-").isdigit():
            channel_id = int(cid)
        else:
            channel_id = cid if cid.startswith("@") else f"@{cid}"

    try:
        member = await bot.get_chat_member(chat_id=channel_id, user_id=user_id)
        if member.status in {
            ChatMemberStatus.CREATOR,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.MEMBER,
        }:
            return True
        if member.status == ChatMemberStatus.RESTRICTED and getattr(member, "is_member", False):
            return True
        return False
    except TelegramAPIError as exc:
        err_text = str(exc).lower()
        logger.warning("Kanal obunasini tekshirishda xatolik (%s): %s", channel_id, exc)
        # User not in chat -> definitely NOT subscribed
        if "user not found" in err_text or "member not found" in err_text or "participant" in err_text:
            return False
        # Otherwise (e.g. bot is not admin / bad chat_id) treat as NOT subscribed so force-sub isn't silently bypassed
        return False


async def get_missing_channels(
    bot: Bot, repo: Repository, config: Config, user_id: int
) -> list[dict[str, str]]:
    channels = await get_required_channels(repo, config)
    missing: list[dict[str, str]] = []
    for ch in channels:
        chat_id = int(ch["id"]) if ch["id"].lstrip("-").isdigit() else ch["id"]
        if not await is_user_subscribed(bot, chat_id, user_id):
            missing.append(ch)
    return missing


def _normalize_url(raw_url: str, fallback_id: str = "") -> str:
    url = (raw_url or "").strip()
    if url.startswith("https://") or url.startswith("http://"):
        return url
    if url.startswith("@"):
        return f"https://t.me/{url.lstrip('@')}"
    if url.startswith("t.me/"):
        return f"https://{url}"
    fid = (fallback_id or "").strip()
    if fid.startswith("@"):
        return f"https://t.me/{fid.lstrip('@')}"
    return "https://t.me/uzscambase"


def build_subscribe_keyboard(channels: list[dict[str, str]] | str) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    if isinstance(channels, str):
        rows.append([InlineKeyboardButton(text="⚜️ Obuna bo'lish / Subscribe", url=_normalize_url(channels))])
    else:
        for i, ch in enumerate(channels, 1):
            label = ch.get("title") or f"Kanal #{i}"
            url = _normalize_url(ch.get("url", ""), ch.get("id", ""))
            rows.append([InlineKeyboardButton(text=f"⚜️ {label}", url=url)])
    rows.append([InlineKeyboardButton(text="✨ Obuna bo'ldim / Check", callback_data="check_subscription")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def build_subscribe_prompt(channels: list[dict[str, str]]) -> str:
    links = "\n".join(
        f"  ▪️ <a href=\"{_normalize_url(ch.get('url', ''), ch.get('id', ''))}\">{ch.get('title') or ch['id']}</a>"
        for ch in channels
    )
    return (
        "🔐 <b>Davom etish uchun quyidagi kanal va guruhlarga obuna bo'ling:</b>\n\n"
        f"{links}\n\n"
        "✨ Obuna bo'lgach, <b>«✨ Obuna bo'ldim / Check»</b> tugmasini bosing."
    )


class UserAccessMiddleware(BaseMiddleware):
    """Foydalanuvchini bazaga saqlash, ban va majburiy obunani tekshirish."""

    def __init__(self, repo: Repository, config: Config):
        self.repo = repo
        self.config = config

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user = data.get("event_from_user")
        if user is None or user.is_bot:
            return await handler(event, data)

        await self.repo.upsert_user(user.id, user.username, user.full_name)

        db_user = await self.repo.get_user(user.id)
        is_admin = await self.repo.is_admin(user.id, self.config.super_admin_ids)

        if db_user and db_user["is_banned"] and not is_admin:
            text = "⛔️ Siz botdan foydalanishdan vaqtincha bloklangansiz."
            if isinstance(event, Message) and event.chat.type == ChatType.PRIVATE:
                await event.answer(text)
            elif isinstance(event, CallbackQuery):
                await event.answer(text, show_alert=True)
            return None

        # Majburiy obuna faqat shaxsiy chatda va oddiy foydalanuvchilar uchun tekshiriladi
        chat = data.get("event_chat")
        is_private = chat is not None and chat.type == ChatType.PRIVATE

        if is_private and not is_admin:
            # Til tanlash va /start (referalni saqlab, avval til tanlash chiqishi uchun) ruxsat etiladi
            if isinstance(event, CallbackQuery) and (
                event.data == "check_subscription" or (event.data or "").startswith("lang:")
            ):
                return await handler(event, data)
            if isinstance(event, Message) and (event.text or "").startswith("/start"):
                return await handler(event, data)

            force_sub = await self.repo.get_setting("force_subscribe", "1")
            if force_sub == "1":
                bot: Bot = data["bot"]
                missing = await get_missing_channels(bot, self.repo, self.config, user.id)
                if missing:
                    prompt = build_subscribe_prompt(missing)
                    kb = build_subscribe_keyboard(missing)
                    if isinstance(event, Message):
                        await event.answer(prompt, reply_markup=kb, disable_web_page_preview=True)
                    elif isinstance(event, CallbackQuery):
                        await event.answer("🔐 Avval barcha kanal va guruhlarga obuna bo'ling!", show_alert=True)
                        if event.message:
                            await event.message.answer(prompt, reply_markup=kb, disable_web_page_preview=True)
                    return None

        return await handler(event, data)
