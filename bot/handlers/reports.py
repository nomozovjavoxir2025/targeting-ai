"""Balance reports by period."""
from __future__ import annotations

from datetime import datetime

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from bot.config import settings
from bot.database.models import TxType, User
from bot.database.repo import totals, totals_by_category
from bot.keyboards.menus import BTN_REPORT, report_periods_kb
from bot.utils.formatting import (
    day_start,
    format_money,
    month_start,
    week_start,
)

router = Router(name="reports")

_PERIODS = {
    "today": ("📅 Bugun", day_start),
    "week": ("🗓 Shu hafta", week_start),
    "month": ("📆 Shu oy", month_start),
    "all": ("∞ Umumiy", lambda: None),
}


@router.message(F.text == BTN_REPORT)
async def report_menu(message: Message) -> None:
    await message.answer(
        "📊 <b>Qaysi davr uchun hisobot?</b>", reply_markup=report_periods_kb()
    )


async def _build_report(session, user: User, period: str) -> str:
    title, since_fn = _PERIODS[period]
    since: datetime | None = since_fn()

    agg = await totals(session, user.id, since)
    cur = settings.currency

    lines = [f"📊 <b>{title}</b>\n"]
    lines.append(f"➕ Kirim:  <b>{format_money(agg['income'], cur)}</b>")
    lines.append(f"➖ Chiqim: <b>{format_money(agg['expense'], cur)}</b>")
    lines.append(f"━━━━━━━━━━━━━━")
    lines.append(f"💰 Balans: <b>{format_money(agg['balance'], cur)}</b>")

    expenses = await totals_by_category(session, user.id, TxType.expense, since)
    if expenses:
        lines.append("\n<b>Chiqim kategoriyalari:</b>")
        for emoji, name, total in expenses[:8]:
            lines.append(f"  {emoji} {name}: {format_money(total, cur)}")

    incomes = await totals_by_category(session, user.id, TxType.income, since)
    if incomes:
        lines.append("\n<b>Kirim kategoriyalari:</b>")
        for emoji, name, total in incomes[:8]:
            lines.append(f"  {emoji} {name}: {format_money(total, cur)}")

    return "\n".join(lines)


@router.callback_query(F.data.startswith("report:"))
async def show_report(callback: CallbackQuery, session, user: User) -> None:
    period = callback.data.split(":", 1)[1]
    if period not in _PERIODS:
        await callback.answer()
        return
    text = await _build_report(session, user, period)
    await callback.message.edit_text(text, reply_markup=report_periods_kb())
    await callback.answer()
