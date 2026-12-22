import logging
from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware, Bot
from aiogram.enums import ChatMemberStatus, ChatType
from aiogram.exceptions import TelegramAPIError
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message, TelegramObject

from config import Config
from database.queries import Repository

logger = logging.getLogger(__name__)


async def is_user_subscribed(bot: Bot, channel_id: str | int, user_id: int) -> bool:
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
        logger.warning("Kanal obunasini tekshirishda xatolik (%s): %s", channel_id, exc)
        # Agar bot kanalda admin bo'lmasa yoki kanal topilmasa, foydalanuvchini bloklab qo'ymaymiz
        return True


def build_subscribe_keyboard(channel_url: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📢 Kanalga obuna bo'lish", url=channel_url)],
            [InlineKeyboardButton(text="✅ Obuna bo'ldim", callback_data="check_subscription")],
        ]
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
            text = "🚫 Siz botdan foydalanishdan vaqtincha bloklangansiz."
            if isinstance(event, Message) and event.chat.type == ChatType.PRIVATE:
                await event.answer(text)
            elif isinstance(event, CallbackQuery):
                await event.answer(text, show_alert=True)
            return None

        # Majburiy obuna faqat shaxsiy chatda va oddiy foydalanuvchilar uchun tekshiriladi
        chat = data.get("event_chat")
        is_private = chat is not None and chat.type == ChatType.PRIVATE

        if is_private and not is_admin:
            # 'check_subscription' callbackining o'zi handlerda tekshiriladi
            if isinstance(event, CallbackQuery) and event.data == "check_subscription":
                return await handler(event, data)

            force_sub = await self.repo.get_setting("force_subscribe", "1")
            if force_sub == "1":
                bot: Bot = data["bot"]
                subscribed = await is_user_subscribed(bot, self.config.channel_id, user.id)
                if not subscribed:
                    prompt = (
                        "🔒 <b>Botdan to'liq foydalanish uchun rasmiy kanalimizga obuna bo'ling:</b>\n\n"
                        f"👉 {self.config.channel_url}\n\n"
                        "Obuna bo'lgach, <b>«✅ Obuna bo'ldim»</b> tugmasini bosing."
                    )
                    kb = build_subscribe_keyboard(self.config.channel_url)
                    if isinstance(event, Message):
                        await event.answer(prompt, reply_markup=kb)
                    elif isinstance(event, CallbackQuery):
                        await event.answer("Avval kanalga obuna bo'ling!", show_alert=True)
                        if event.message:
                            await event.message.answer(prompt, reply_markup=kb)
                    return None

        return await handler(event, data)
