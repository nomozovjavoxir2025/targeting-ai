"""Adding income / expense — both quick-entry and step-by-step flows."""
from __future__ import annotations

from decimal import Decimal

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.config import settings
from bot.database.models import TxType, User
from bot.database.repo import (
    add_transaction,
    get_category,
    list_categories,
    totals,
)
from bot.keyboards.menus import (
    BTN_EXPENSE,
    BTN_INCOME,
    categories_kb,
    main_menu,
    skip_note_kb,
)
from bot.states.forms import AddTransaction
from bot.utils.formatting import format_money, parse_amount, parse_quick_entry

router = Router(name="transactions")


async def _save(
    message: Message,
    session,
    user: User,
    ttype: TxType,
    amount: Decimal,
    category_id: int | None,
    note: str | None,
) -> None:
    """Persist a transaction and reply with the updated balance."""
    await add_transaction(
        session, user.id, ttype, amount, category_id=category_id, note=note
    )
    bal = await totals(session, user.id)
    label = "Kirim" if ttype == TxType.income else "Chiqim"
    sign = "➕" if ttype == TxType.income else "➖"
    note_line = f"\n📝 {note}" if note else ""
    await message.answer(
        f"✅ <b>{label} saqlandi</b>\n"
        f"{sign} {format_money(amount, settings.currency)}{note_line}\n\n"
        f"💰 Joriy balans: <b>{format_money(bal['balance'], settings.currency)}</b>",
        reply_markup=main_menu(),
    )


# --- Quick entry: "+50000 oylik" / "-12000 taksi" --------------------------


@router.message(F.text.regexp(r"^\s*[+-]\s*[\d\s.,]+"))
async def quick_entry(message: Message, session, user: User) -> None:
    sign, amount, note = parse_quick_entry(message.text)
    if amount is None:
        await message.answer("Summani tushunmadim. Masalan: <code>+50000 oylik</code>")
        return
    ttype = TxType.expense if sign == "-" else TxType.income
    await _save(message, session, user, ttype, amount, None, note)


# --- Step-by-step flow -----------------------------------------------------


@router.message(F.text == BTN_INCOME)
async def start_income(message: Message, state: FSMContext) -> None:
    await state.set_state(AddTransaction.amount)
    await state.update_data(ttype=TxType.income.value)
    await message.answer("➕ <b>Kirim summasini</b> kiriting (masalan 50000):")


@router.message(F.text == BTN_EXPENSE)
async def start_expense(message: Message, state: FSMContext) -> None:
    await state.set_state(AddTransaction.amount)
    await state.update_data(ttype=TxType.expense.value)
    await message.answer("➖ <b>Chiqim summasini</b> kiriting (masalan 12000):")


@router.message(AddTransaction.amount)
async def got_amount(
    message: Message, state: FSMContext, session, user: User
) -> None:
    amount = parse_amount(message.text or "")
    if amount is None:
        await message.answer("❌ Noto'g'ri summa. Faqat musbat son kiriting:")
        return
    data = await state.get_data()
    ttype = TxType(data["ttype"])
    await state.update_data(amount=str(amount))

    cats = await list_categories(session, user.id, ttype)
    await state.set_state(AddTransaction.category)
    await message.answer(
        "🏷 <b>Kategoriyani</b> tanlang:", reply_markup=categories_kb(cats)
    )


@router.callback_query(AddTransaction.category, F.data.startswith("pick_cat:"))
async def picked_category(
    callback: CallbackQuery, state: FSMContext
) -> None:
    category_id = int(callback.data.split(":", 1)[1]) or None
    await state.update_data(category_id=category_id)
    await state.set_state(AddTransaction.note)
    await callback.message.edit_text(
        "📝 <b>Izoh</b> qo'shasizmi? Matn yuboring yoki tugmani bosing.",
        reply_markup=skip_note_kb(),
    )
    await callback.answer()


async def _finalize(
    message: Message, state: FSMContext, session, user: User, note: str | None
) -> None:
    data = await state.get_data()
    await state.clear()
    ttype = TxType(data["ttype"])
    amount = Decimal(data["amount"])
    category_id = data.get("category_id")
    if category_id is not None:
        # Make sure the category still belongs to this user.
        cat = await get_category(session, user.id, category_id)
        category_id = cat.id if cat else None
    await _save(message, session, user, ttype, amount, category_id, note)


@router.message(AddTransaction.note)
async def got_note(
    message: Message, state: FSMContext, session, user: User
) -> None:
    note = (message.text or "").strip() or None
    await _finalize(message, state, session, user, note)


@router.callback_query(AddTransaction.note, F.data == "skip_note")
async def skip_note(
    callback: CallbackQuery, state: FSMContext, session, user: User
) -> None:
    await callback.message.edit_text("Saqlanmoqda…")
    await _finalize(callback.message, state, session, user, None)
    await callback.answer()


# --- Cancel (shared) -------------------------------------------------------


@router.callback_query(F.data == "cancel")
async def cancel_callback(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text("❌ Bekor qilindi.")
    await callback.answer()
