"""Aggregate all handler routers into one importable router."""
from aiogram import Router

from bot.handlers import categories, export, reports, start, transactions


def get_handlers_router() -> Router:
    router = Router(name="root")
    # start first (commands), then specific button/flow routers.
    router.include_router(start.router)
    router.include_router(transactions.router)
    router.include_router(reports.router)
    router.include_router(categories.router)
    router.include_router(export.router)
    return router
