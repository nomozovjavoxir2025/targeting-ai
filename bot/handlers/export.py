"""Export all of a user's transactions to a CSV file."""
from __future__ import annotations

import csv
import io
from datetime import datetime, timezone

from aiogram import F, Router
from aiogram.types import BufferedInputFile, Message

from bot.config import settings
from bot.database.models import TxType, User
from bot.database.repo import all_transactions, totals
from bot.keyboards.menus import BTN_EXPORT, main_menu
from bot.utils.formatting import format_money

router = Router(name="export")


@router.message(F.text == BTN_EXPORT)
async def export_csv(message: Message, session, user: User) -> None:
    rows = await all_transactions(session, user.id)
    if not rows:
        await message.answer(
            "Hozircha eksport qiladigan amal yo'q.", reply_markup=main_menu()
        )
        return

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["Sana", "Tur", "Kategoriya", "Summa", "Izoh"])
    for tx in rows:
        writer.writerow(
            [
                tx.created_at.strftime("%Y-%m-%d %H:%M"),
                "Kirim" if tx.type == TxType.income else "Chiqim",
                tx.category.name if tx.category else "-",
                f"{tx.amount:.2f}",
                tx.note or "",
            ]
        )

    data = buffer.getvalue().encode("utf-8-sig")  # BOM -> Excel reads UTF-8
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M")
    file = BufferedInputFile(data, filename=f"hisobot_{stamp}.csv")

    agg = await totals(session, user.id)
    caption = (
        f"📤 <b>{len(rows)} ta amal</b> eksport qilindi.\n"
        f"💰 Balans: <b>{format_money(agg['balance'], settings.currency)}</b>"
    )
    await message.answer_document(file, caption=caption, reply_markup=main_menu())
