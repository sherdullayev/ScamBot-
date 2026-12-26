import asyncio
import logging
from datetime import datetime, timezone

from aiogram import Bot

from config import Config
from database.queries import Repository
from services.referrals import get_top_referrers

logger = logging.getLogger(__name__)


async def build_monthly_report_text(repo: Repository) -> str:
    stats = await repo.get_stats()
    top = await get_top_referrers(repo, limit=5)
    medals = {1: "🥇", 2: "🥈", 3: "🥉"}
    if top:
        lines = []
        for idx, (uid, cnt) in enumerate(top, 1):
            db_u = await repo.get_user(uid)
            name = db_u["full_name"] if db_u and db_u.get("full_name") else f"ID {uid}"
            lines.append(f"  {medals.get(idx, f'{idx}.')} {name} — <b>{cnt}</b>")
        top_text = "\n".join(lines)
    else:
        top_text = "  <i>—</i>"

    now_label = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return (
        f"📊 <b>OYLIK HISOBOT ({now_label})</b>\n\n"
        f"👥 Jami foydalanuvchilar: <b>{stats.get('users_total', 0)}</b>\n"
        f"🗂 Qora ro'yxat (tasdiqlangan): <b>{stats.get('blacklist_approved', 0)}</b>\n"
        f"⏳ Ko'rib chiqilayotgan shikoyatlar: <b>{stats.get('blacklist_pending', 0)}</b>\n"
        f"✅ Hal qilingan holatlar: <b>{stats.get('blacklist_resolved', 0)}</b>\n"
        f"🛡 Tasdiqlangan profillar: <b>{stats.get('profiles_approved', 0)}</b>\n\n"
        f"👑 <b>TOP-5 Referallar:</b>\n{top_text}"
    )


async def send_report_to_all_admins(
    bot: Bot, repo: Repository, config: Config, text: str, reply_markup=None
) -> None:
    admins = await repo.list_admins(config.super_admin_ids)
    sent_ids: set[int] = set()
    for adm in admins:
        aid = int(adm["tg_id"])
        if aid in sent_ids:
            continue
        sent_ids.add(aid)
        try:
            await bot.send_message(aid, text, reply_markup=reply_markup, disable_web_page_preview=True)
        except Exception as exc:
            logger.warning("Admin DM (%s) ga xabar yuborib bo'lmadi: %s", aid, exc)


async def monthly_report_scheduler(bot: Bot, repo: Repository, config: Config) -> None:
    """Har oyning 5-sanasida katta admin (owner) ga oylik hisobot yuboradi."""
    while True:
        try:
            now = datetime.now(timezone.utc)
            if now.day == 5 and config.super_admin_ids:
                month_key = now.strftime("%Y-%m")
                last_sent = await repo.get_setting("last_monthly_report", "")
                if last_sent != month_key:
                    owner_id = config.super_admin_ids[0]
                    report_text = await build_monthly_report_text(repo)
                    await bot.send_message(owner_id, report_text, disable_web_page_preview=True)
                    await repo.set_setting("last_monthly_report", month_key)
                    logger.info("Oylik hisobot owner (%s) ga yuborildi: %s", owner_id, month_key)
        except Exception as exc:
            logger.warning("Oylik hisobot scheduler xatoligi: %s", exc)
        await asyncio.sleep(3600)
