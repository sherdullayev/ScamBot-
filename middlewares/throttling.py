import time
from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import Message, TelegramObject


class ThrottlingMiddleware(BaseMiddleware):
    """Oddiy anti-flood middleware (tez-tez xabar yuborishni cheklash)."""

    def __init__(self, rate_limit: float = 0.6):
        self.rate_limit = rate_limit
        self._last_seen: dict[int, float] = {}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        if not isinstance(event, Message) or not event.from_user:
            return await handler(event, data)

        # Media group (album) bir vaqtda bir nechta Message bo'lib keladi — cheklamaymiz
        if event.media_group_id:
            return await handler(event, data)

        uid = event.from_user.id
        now = time.monotonic()
        last = self._last_seen.get(uid, 0.0)
        if now - last < self.rate_limit:
            return None
        self._last_seen[uid] = now
        return await handler(event, data)
