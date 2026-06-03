"""Middleware that opens a DB session and resolves the current user.

It injects ``session`` (AsyncSession) and ``user`` (our User model) into every
handler call, so handlers never touch the session factory directly.
"""
from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User as TgUser

from bot.database.engine import session_maker
from bot.database.repo import get_or_create_user


class DbSessionMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        tg_user: TgUser | None = data.get("event_from_user")
        async with session_maker() as session:
            data["session"] = session
            if tg_user is not None and not tg_user.is_bot:
                user, _ = await get_or_create_user(
                    session,
                    telegram_id=tg_user.id,
                    full_name=tg_user.full_name,
                    username=tg_user.username,
                )
                data["user"] = user
            return await handler(event, data)
