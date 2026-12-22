from datetime import datetime, timezone, timedelta
import html
import json
import re
from typing import Any

UZ_TZ = timezone(timedelta(hours=5))


def now_str() -> str:
    return datetime.now(UZ_TZ).strftime("%Y-%m-%d %H:%M")


def esc(value: Any) -> str:
    if value is None:
        return ""
    return html.escape(str(value), quote=False)


def not_command(message: Any) -> bool:
    text = getattr(message, "text", None)
    return not (isinstance(text, str) and text.startswith("/"))


def normalize_username(raw: str | None) -> str | None:
    if not raw:
        return None
    cleaned = raw.strip()
    if cleaned.startswith("https://t.me/"):
        cleaned = cleaned.removeprefix("https://t.me/")
    elif cleaned.startswith("http://t.me/"):
        cleaned = cleaned.removeprefix("http://t.me/")
    elif cleaned.startswith("t.me/"):
        cleaned = cleaned.removeprefix("t.me/")
    cleaned = cleaned.lstrip("@").strip().split("/")[0].split("?")[0].lower()
    if not cleaned or not re.fullmatch(r"[a-z0-9_]{3,32}", cleaned):
        return None
    return cleaned


def normalize_digits(raw: str | None) -> str | None:
    if not raw:
        return None
    digits = re.sub(r"\D", "", raw)
    return digits if len(digits) >= 7 else None


def mask_card(card: str | None) -> str:
    if not card:
        return "—"
    digits = re.sub(r"\D", "", card)
    if len(digits) < 8:
        return esc(card)
    return f"{digits[:4]} {'*' * max(4, len(digits) - 8)} {digits[-4:]}"


def mask_phone(phone: str | None) -> str:
    if not phone:
        return "—"
    digits = re.sub(r"\D", "", phone)
    if len(digits) < 7:
        return esc(phone)
    return f"+{digits[:3]} *** ** {digits[-4:]}"


def format_card_display(card: str | None, mask: bool = False) -> str:
    if not card:
        return "Ko'rsatilmagan"
    if mask:
        return mask_card(card)
    digits = re.sub(r"\D", "", card)
    if len(digits) == 16:
        return " ".join(digits[i : i + 4] for i in range(0, 16, 4))
    return esc(card)


def format_phone_display(phone: str | None, mask: bool = False) -> str:
    if not phone:
        return "Ko'rsatilmagan"
    if mask:
        return mask_phone(phone)
    digits = re.sub(r"\D", "", phone)
    if digits.startswith("998") and len(digits) == 12:
        return f"+{digits[:3]} {digits[3:5]} {digits[5:8]} {digits[8:10]} {digits[10:12]}"
    return f"+{digits}" if digits else esc(phone)


def parse_evidence(evidence_json: str | None) -> list[dict[str, str]]:
    if not evidence_json:
        return []
    try:
        data = json.loads(evidence_json)
        return data if isinstance(data, list) else []
    except json.JSONDecodeError:
        return []


def dump_evidence(items: list[dict[str, str]]) -> str:
    return json.dumps(items, ensure_ascii=False)


def parse_search_query(raw: str) -> dict[str, str | int | None]:
    text = raw.strip()
    tg_id: int | None = None
    username: str | None = None
    digits = re.sub(r"\D", "", text)

    if text.lstrip("-").isdigit() and len(text) <= 13:
        # Could be Telegram ID (usually 6-12 digits) or phone/card
        num = int(text)
        if 10000 <= num <= 999999999999 and not (digits.startswith("998") and len(digits) == 12) and len(digits) != 16:
            tg_id = num

    if text.startswith("@") or "t.me/" in text or re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{3,31}", text):
        username = normalize_username(text)

    return {
        "raw": text,
        "tg_id": tg_id,
        "username": username,
        "digits": digits if len(digits) >= 7 else None,
    }


def channel_post_link(channel_id: str | int, msg_id: int | None) -> str | None:
    if not msg_id:
        return None
    if isinstance(channel_id, str) and channel_id.startswith("@"):
        return f"https://t.me/{channel_id.lstrip('@')}/{msg_id}"
    raw = str(channel_id)
    if raw.startswith("-100"):
        return f"https://t.me/c/{raw[4:]}/{msg_id}"
    return None


def category_badge(category: str) -> str:
    if category == "scam":
        return "🔴 SCAM (Firibgarlik)"
    return "🟠 MUAMMOLI (Qarz / Kelishuv buzilishi)"


def role_badge(role_type: str) -> str:
    mapping = {
        "reseller": "🛡 Tasdiqlangan Reseller",
        "garant": "🤝 Rasmiy Garant",
        "admin": "👑 Loyiha Admini",
    }
    return mapping.get(role_type, "🛡 Reseller")
