from aiogram import Router

from handlers import admin, appeal, blacklist, nominations, report, reseller, search, start


def setup_routers() -> Router:
    root = Router(name="root")
    # start (cancel, /start, help) va admin birinchi navbatda ulanadi
    root.include_router(start.router)
    root.include_router(admin.router)
    root.include_router(blacklist.router)
    root.include_router(search.router)
    root.include_router(report.router)
    root.include_router(reseller.router)
    root.include_router(nominations.router)
    root.include_router(appeal.router)
    return root
