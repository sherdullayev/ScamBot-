import asyncio
from collections import defaultdict
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

_USER_MEDIA_LOCKS: dict[int, asyncio.Lock] = defaultdict(asyncio.Lock)


def extract_media_item(message: Message) -> dict[str, str] | None:
    """Xabardan rasm, video yoki hujjat file_id sini ajratib oladi."""
    if message.photo:
        return {"type": "photo", "file_id": message.photo[-1].file_id}
    if message.video:
        return {"type": "video", "file_id": message.video.file_id}
    if message.document:
        return {"type": "document", "file_id": message.document.file_id}
    return None


async def append_fsm_media(
    state: FSMContext,
    user_id: int,
    item: dict[str, str],
    max_items: int = 10,
) -> int:
    """Media guruh (albom) yuborilganda poygasiz (race-free) tarzda FSM ro'yxatiga qo'shadi."""
    async with _USER_MEDIA_LOCKS[user_id]:
        data = await state.get_data()
        evidence: list[dict[str, str]] = list(data.get("evidence", []))
        if len(evidence) < max_items:
            evidence.append(item)
            await state.update_data(evidence=evidence)
        return len(evidence)
