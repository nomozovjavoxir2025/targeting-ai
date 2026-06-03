"""Data-access helpers.

Every function takes an :class:`AsyncSession` and operates on a single user's
data, keeping each team member's ledger isolated.
"""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import func, select

from bot.database.models import Category, Transaction, TxType, User

# Categories created automatically for every new user.
DEFAULT_CATEGORIES: list[tuple[str, TxType, str]] = [
    ("Oylik", TxType.income, "💼"),
    ("Savdo", TxType.income, "🛒"),
    ("Boshqa kirim", TxType.income, "➕"),
    ("Oziq-ovqat", TxType.expense, "🍎"),
    ("Transport", TxType.expense, "🚕"),
    ("Ijara", TxType.expense, "🏠"),
    ("Kommunal", TxType.expense, "💡"),
    ("Boshqa chiqim", TxType.expense, "➖"),
]


async def get_or_create_user(
    session, telegram_id: int, full_name: str, username: str | None
) -> tuple[User, bool]:
    """Return the user, creating them (with default categories) if new."""
    user = await session.scalar(
        select(User).where(User.telegram_id == telegram_id)
    )
    if user:
        return user, False

    user = User(telegram_id=telegram_id, full_name=full_name, username=username)
    session.add(user)
    await session.flush()  # assign user.id

    for name, ttype, emoji in DEFAULT_CATEGORIES:
        session.add(
            Category(user_id=user.id, name=name, type=ttype, emoji=emoji)
        )
    await session.commit()
    return user, True


async def list_categories(
    session, user_id: int, ttype: TxType | None = None
) -> list[Category]:
    stmt = select(Category).where(Category.user_id == user_id)
    if ttype is not None:
        stmt = stmt.where(Category.type == ttype)
    stmt = stmt.order_by(Category.id)
    return list(await session.scalars(stmt))


async def get_category(session, user_id: int, category_id: int) -> Category | None:
    return await session.scalar(
        select(Category).where(
            Category.id == category_id, Category.user_id == user_id
        )
    )


async def add_category(
    session, user_id: int, name: str, ttype: TxType, emoji: str = "📁"
) -> Category:
    category = Category(user_id=user_id, name=name, type=ttype, emoji=emoji)
    session.add(category)
    await session.commit()
    return category


async def delete_category(session, user_id: int, category_id: int) -> bool:
    category = await get_category(session, user_id, category_id)
    if not category:
        return False
    await session.delete(category)
    await session.commit()
    return True


async def add_transaction(
    session,
    user_id: int,
    ttype: TxType,
    amount: Decimal,
    category_id: int | None = None,
    note: str | None = None,
) -> Transaction:
    tx = Transaction(
        user_id=user_id,
        type=ttype,
        amount=amount,
        category_id=category_id,
        note=note,
    )
    session.add(tx)
    await session.commit()
    return tx


async def totals(
    session, user_id: int, since: datetime | None = None
) -> dict[str, Decimal]:
    """Sum income and expense for a user, optionally since a given time."""
    stmt = select(Transaction.type, func.coalesce(func.sum(Transaction.amount), 0)).where(
        Transaction.user_id == user_id
    )
    if since is not None:
        stmt = stmt.where(Transaction.created_at >= since)
    stmt = stmt.group_by(Transaction.type)

    result = {TxType.income: Decimal(0), TxType.expense: Decimal(0)}
    for ttype, total in await session.execute(stmt):
        result[ttype] = Decimal(total)
    return {
        "income": result[TxType.income],
        "expense": result[TxType.expense],
        "balance": result[TxType.income] - result[TxType.expense],
    }


async def totals_by_category(
    session, user_id: int, ttype: TxType, since: datetime | None = None
) -> list[tuple[str, str, Decimal]]:
    """Return (emoji, name, sum) grouped by category for a transaction type."""
    stmt = (
        select(
            Category.emoji,
            Category.name,
            func.coalesce(func.sum(Transaction.amount), 0),
        )
        .join(Transaction, Transaction.category_id == Category.id)
        .where(Transaction.user_id == user_id, Transaction.type == ttype)
    )
    if since is not None:
        stmt = stmt.where(Transaction.created_at >= since)
    stmt = stmt.group_by(Category.id).order_by(
        func.sum(Transaction.amount).desc()
    )
    return [(e, n, Decimal(s)) for e, n, s in await session.execute(stmt)]


async def recent_transactions(
    session, user_id: int, limit: int = 10
) -> list[Transaction]:
    stmt = (
        select(Transaction)
        .where(Transaction.user_id == user_id)
        .order_by(Transaction.created_at.desc())
        .limit(limit)
    )
    return list(await session.scalars(stmt))


async def all_transactions(session, user_id: int) -> list[Transaction]:
    stmt = (
        select(Transaction)
        .where(Transaction.user_id == user_id)
        .order_by(Transaction.created_at.asc())
    )
    return list(await session.scalars(stmt))
