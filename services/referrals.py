import json
from typing import Any

from config import Config
from database.queries import Repository

REQUIRED_CHANNELS_KEY = "required_channels"
REF_STATS_KEY = "ref_stats"


async def get_required_channels(repo: Repository, config: Config) -> list[dict[str, str]]:
    raw = await repo.get_setting(REQUIRED_CHANNELS_KEY, "")
    if raw:
        try:
            data = json.loads(raw)
            if isinstance(data, list) and data:
                return [
                    {
                        "id": str(item["id"]),
                        "url": str(item["url"]),
                        "title": str(item.get("title") or item["id"]),
                    }
                    for item in data
                    if isinstance(item, dict) and item.get("id") and item.get("url")
                ]
        except Exception:
            pass
    # Default fallback to main channel from config
    if config.channel_id and config.channel_url:
        return [{"id": str(config.channel_id), "url": config.channel_url, "title": str(config.channel_id)}]
    return []


async def save_required_channels(repo: Repository, channels: list[dict[str, str]]) -> None:
    await repo.set_setting(REQUIRED_CHANNELS_KEY, json.dumps(channels, ensure_ascii=False))


async def add_required_channel(
    repo: Repository,
    config: Config,
    chat_id: str,
    url: str,
    title: str | None = None,
) -> list[dict[str, str]]:
    channels = await get_required_channels(repo, config)
    clean_id = str(chat_id).strip()
    channels = [c for c in channels if str(c["id"]).lower() != clean_id.lower()]
    channels.append({"id": clean_id, "url": url.strip(), "title": (title or clean_id).strip()})
    await save_required_channels(repo, channels)
    return channels


async def remove_required_channel(repo: Repository, config: Config, index: int) -> list[dict[str, str]]:
    channels = await get_required_channels(repo, config)
    if 0 <= index < len(channels):
        channels.pop(index)
    await save_required_channels(repo, channels)
    return channels


async def _get_ref_stats(repo: Repository) -> dict[str, int]:
    raw = await repo.get_setting(REF_STATS_KEY, "{}")
    try:
        data = json.loads(raw or "{}")
        if isinstance(data, dict):
            return {str(k): int(v) for k, v in data.items()}
    except Exception:
        pass
    return {}


async def _save_ref_stats(repo: Repository, stats: dict[str, int]) -> None:
    await repo.set_setting(REF_STATS_KEY, json.dumps(stats))


async def record_pending_referral(repo: Repository, new_user_id: int, referrer_id: int) -> bool:
    if new_user_id == referrer_id or referrer_id <= 0:
        return False
    # Never count twice
    if await repo.get_setting(f"ref_confirmed:{new_user_id}", ""):
        return False
    if await repo.get_setting(f"ref_pending:{new_user_id}", ""):
        return False
    await repo.set_setting(f"ref_pending:{new_user_id}", str(referrer_id))
    return True


async def confirm_referral_if_pending(repo: Repository, new_user_id: int) -> int | None:
    if await repo.get_setting(f"ref_confirmed:{new_user_id}", ""):
        return None
    pending_raw = await repo.get_setting(f"ref_pending:{new_user_id}", "")
    if not pending_raw or not pending_raw.isdigit():
        return None
    referrer_id = int(pending_raw)
    if referrer_id == new_user_id:
        return None
    await repo.set_setting(f"ref_confirmed:{new_user_id}", str(referrer_id))
    stats = await _get_ref_stats(repo)
    key = str(referrer_id)
    stats[key] = stats.get(key, 0) + 1
    await _save_ref_stats(repo, stats)
    ref_map = await get_referral_map(repo)
    ref_map[str(new_user_id)] = referrer_id
    await save_referral_map(repo, ref_map)
    return referrer_id


async def get_referral_count(repo: Repository, user_id: int) -> int:
    stats = await _get_ref_stats(repo)
    return stats.get(str(user_id), 0)


async def get_top_referrers(repo: Repository, limit: int = 10) -> list[tuple[int, int]]:
    stats = await _get_ref_stats(repo)
    items = [(int(uid), int(cnt)) for uid, cnt in stats.items() if uid.isdigit() and int(cnt) > 0]
    items.sort(key=lambda x: x[1], reverse=True)
    return items[:limit]


async def get_referral_map(repo: Repository) -> dict[str, int]:
    raw = await repo.get_setting("ref_map", "{}")
    try:
        data = json.loads(raw or "{}")
        if isinstance(data, dict):
            return {str(k): int(v) for k, v in data.items()}
    except Exception:
        pass
    return {}


async def save_referral_map(repo: Repository, ref_map: dict[str, int]) -> None:
    await repo.set_setting("ref_map", json.dumps(ref_map))


async def recheck_active_referrals(bot, repo: Repository, config: Config) -> tuple[int, int]:
    """Anti-fake himoya: kanal/guruhdan chiqib ketgan referallarni qayta tekshiradi."""
    from middlewares.subscription import get_missing_channels

    ref_map = await get_referral_map(repo)
    if not ref_map:
        return 0, 0
    stats = await _get_ref_stats(repo)
    checked = 0
    removed = 0
    for invited_str, referrer_id in list(ref_map.items()):
        if not invited_str.isdigit():
            continue
        invited_id = int(invited_str)
        checked += 1
        missing = await get_missing_channels(bot, repo, config, invited_id)
        if missing:
            removed += 1
            ref_map.pop(invited_str, None)
            rkey = str(referrer_id)
            if stats.get(rkey, 0) > 0:
                stats[rkey] = max(0, stats[rkey] - 1)
    if removed > 0:
        await save_referral_map(repo, ref_map)
        await _save_ref_stats(repo, stats)
    return checked, removed
