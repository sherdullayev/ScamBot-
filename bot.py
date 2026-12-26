import asyncio
import logging
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramAPIError
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    BotCommand,
    BotCommandScopeAllGroupChats,
    BotCommandScopeChat,
    BotCommandScopeDefault,
)
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

from config import Config
from database.db import Database
from database.queries import Repository
from handlers import setup_routers
from middlewares.subscription import UserAccessMiddleware
from middlewares.throttling import ThrottlingMiddleware
from services.scheduler import monthly_report_scheduler


async def setup_bot_commands(bot: Bot, config: Config) -> None:
    user_commands = [
        BotCommand(command="start", description="Botni ishga tushirish / Asosiy menyu"),
        BotCommand(command="search", description="Baza bo'yicha tekshirish"),
        BotCommand(command="blacklist", description="Qora ro'yxatni ko'rish"),
        BotCommand(command="report", description="Shikoyat yuborish"),
        BotCommand(command="reseller", description="Reseller va Admin profillari"),
        BotCommand(command="nominations", description="Oy va yil nominatsiyalari"),
        BotCommand(command="appeal", description="Apellyatsiya topshirish"),
        BotCommand(command="help", description="Qoidalar va yordam"),
        BotCommand(command="cancel", description="Joriy amalni bekor qilish"),
    ]
    await bot.set_my_commands(user_commands, scope=BotCommandScopeDefault())

    group_commands = [
        BotCommand(command="myid", description="Guruh va foydalanuvchi ID sini olish"),
    ]
    await bot.set_my_commands(group_commands, scope=BotCommandScopeAllGroupChats())

    admin_commands = user_commands + [
        BotCommand(command="admin", description="Administrator paneli"),
        BotCommand(command="myid", description="Telegram ID ni ko'rish"),
    ]
    for admin_id in config.super_admin_ids:
        try:
            await bot.set_my_commands(admin_commands, scope=BotCommandScopeChat(chat_id=admin_id))
        except TelegramAPIError:
            pass


async def health_handler(_request: web.Request) -> web.Response:
    return web.json_response({"status": "ok", "service": "uzscambase-bot"})


def create_dispatcher(repo: Repository, config: Config) -> Dispatcher:
    dp = Dispatcher(storage=MemoryStorage())

    access_mw = UserAccessMiddleware(repo=repo, config=config)
    throttle_mw = ThrottlingMiddleware(rate_limit=0.5)
    dp.message.middleware(throttle_mw)
    dp.message.middleware(access_mw)
    dp.callback_query.middleware(access_mw)

    dp["repo"] = repo
    dp["config"] = config
    dp.include_router(setup_routers())
    return dp


async def run_webhook(bot: Bot, dp: Dispatcher, db: Database, config: Config) -> None:
    app = web.Application()
    app.router.add_get("/", health_handler)
    app.router.add_get("/health", health_handler)

    webhook_path = "/webhook"
    webhook_url = f"{config.webhook_base_url}{webhook_path}"

    async def on_startup(_app: web.Application) -> None:
        await setup_bot_commands(bot, config)
        await bot.set_webhook(
            url=webhook_url,
            secret_token=config.webhook_secret,
            drop_pending_updates=True,
        )
        logging.info("Webhook o'rnatildi: %s", webhook_url)
        asyncio.create_task(monthly_report_scheduler(bot, dp["repo"], config))

    async def on_shutdown(_app: web.Application) -> None:
        await db.close()
        await bot.session.close()

    app.on_startup.append(on_startup)
    app.on_shutdown.append(on_shutdown)

    handler = SimpleRequestHandler(
        dispatcher=dp,
        bot=bot,
        secret_token=config.webhook_secret,
    )
    handler.register(app, path=webhook_path)
    setup_application(app, dp, bot=bot)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, host="0.0.0.0", port=config.port)
    await site.start()
    logging.info("Webhook server 0.0.0.0:%s da ishlamoqda...", config.port)

    try:
        await asyncio.Event().wait()
    finally:
        await runner.cleanup()


async def run_polling(bot: Bot, dp: Dispatcher, db: Database, config: Config) -> None:
    try:
        logging.info("Bot polling rejimida ishga tushmoqda (@uzscambase)...")
        await setup_bot_commands(bot, config)
        await bot.delete_webhook(drop_pending_updates=True)
        asyncio.create_task(monthly_report_scheduler(bot, dp["repo"], config))
        await dp.start_polling(bot)
    finally:
        await db.close()
        await bot.session.close()


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    config = Config.from_env()
    db = Database(config.db_path, database_url=config.database_url)
    await db.connect()
    repo = Repository(db)

    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = create_dispatcher(repo, config)

    if config.webhook_base_url:
        await run_webhook(bot, dp, db, config)
    else:
        await run_polling(bot, dp, db, config)


if __name__ == "__main__":
    asyncio.run(main())
