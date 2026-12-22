from dataclasses import dataclass
import os
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse
from dotenv import load_dotenv

load_dotenv()


def _parse_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "ha", "on"}


def _parse_int_list(value: str | None) -> tuple[int, ...]:
    if not value:
        return ()
    result: list[int] = []
    for part in value.split(","):
        cleaned = part.strip()
        if cleaned.lstrip("-").isdigit():
            result.append(int(cleaned))
    return tuple(result)


def _parse_channel_id(value: str | None, default: str) -> str | int:
    raw = (value or default).strip()
    if raw.lstrip("-").isdigit():
        return int(raw)
    return raw


def sanitize_database_url(url: str | None) -> str | None:
    if not url or not url.strip():
        return None
    cleaned = url.strip()
    if cleaned.startswith("postgres://"):
        cleaned = "postgresql://" + cleaned.removeprefix("postgres://")
    parsed = urlparse(cleaned)
    if parsed.query:
        filtered = [(k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True) if k.lower() != "channel_binding"]
        cleaned = urlunparse(parsed._replace(query=urlencode(filtered)))
    return cleaned


@dataclass(frozen=True)
class Config:
    bot_token: str
    channel_id: str | int
    channel_url: str
    admin_group_id: int
    super_admin_ids: tuple[int, ...]
    mask_sensitive_in_channel: bool
    publish_reseller_to_channel: bool
    min_reseller_trades: int
    db_path: Path
    database_url: str | None
    webhook_base_url: str | None
    webhook_secret: str
    port: int

    @property
    def review_chat_ids(self) -> tuple[int, ...]:
        if self.admin_group_id:
            return (self.admin_group_id,)
        return self.super_admin_ids

    @classmethod
    def from_env(cls) -> "Config":
        bot_token = os.getenv("BOT_TOKEN", "").strip()
        if not bot_token:
            raise ValueError("BOT_TOKEN .env faylida ko'rsatilmagan!")

        admin_group_raw = os.getenv("ADMIN_GROUP_ID", "0").strip()
        admin_group_id = int(admin_group_raw) if admin_group_raw.lstrip("-").isdigit() else 0

        min_trades_raw = os.getenv("MIN_RESELLER_TRADES", "50").strip()
        min_reseller_trades = int(min_trades_raw) if min_trades_raw.isdigit() else 50

        db_url_raw = sanitize_database_url(os.getenv("DATABASE_URL"))

        # Render avtomatik RENDER_EXTERNAL_URL beradi; Koyeb/boshqalar uchun WEBHOOK_BASE_URL ishlatiladi
        webhook_url = (
            os.getenv("WEBHOOK_BASE_URL", "").strip()
            or os.getenv("RENDER_EXTERNAL_URL", "").strip()
            or None
        )
        if webhook_url:
            webhook_url = webhook_url.rstrip("/")

        port_raw = os.getenv("PORT", "8080").strip()
        port = int(port_raw) if port_raw.isdigit() else 8080

        return cls(
            bot_token=bot_token,
            channel_id=_parse_channel_id(os.getenv("CHANNEL_ID"), "@uzscambase"),
            channel_url=os.getenv("CHANNEL_URL", "https://t.me/uzscambase").strip(),
            admin_group_id=admin_group_id,
            super_admin_ids=_parse_int_list(os.getenv("SUPER_ADMIN_IDS")),
            mask_sensitive_in_channel=_parse_bool(os.getenv("MASK_SENSITIVE_IN_CHANNEL"), True),
            publish_reseller_to_channel=_parse_bool(os.getenv("PUBLISH_RESELLER_TO_CHANNEL"), True),
            min_reseller_trades=min_reseller_trades,
            db_path=Path(os.getenv("DB_PATH", "data/scambot.db")),
            database_url=db_url_raw,
            webhook_base_url=webhook_url,
            webhook_secret=os.getenv("WEBHOOK_SECRET", "uzscambase_secret_key").strip() or "uzscambase_secret_key",
            port=port,
        )
