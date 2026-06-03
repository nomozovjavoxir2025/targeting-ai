"""Managing categories: list, add, delete."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.database.models import TxType, User
from bot.database.repo import (
    add_category,
    delete_category,
    get_category,
    list_categories,
)
from bot.keyboards.menus import (
    BTN_CATEGORIES,
    confirm_delete_kb,
    main_menu,
    manage_categories_kb,
)
from bot.states.forms import AddCategory

router = Router(name="categories")


async def _render_list(session, user: User) -> tuple[str, object]:
    cats = await list_categories(session, user.id)
    text = (
        "🏷 <b>Kategoriyalar</b>\n"
        "🟢 — kirim, 🔴 — chiqim\n\n"
        "O'chirish uchun kategoriyani bosing yoki yangisini qo'shing."
    )
    return text, manage_categories_kb(cats)


@router.message(F.text == BTN_CATEGORIES)
async def categories_menu(message: Message, session, user: User) -> None:
    text, kb = await _render_list(session, user)
    await message.answer(text, reply_markup=kb)


# --- Delete ----------------------------------------------------------------


@router.callback_query(F.data.startswith("delcat:"))
async def ask_delete(callback: CallbackQuery, session, user: User) -> None:
    category_id = int(callback.data.split(":", 1)[1])
    cat = await get_category(session, user.id, category_id)
    if not cat:
        await callback.answer("Topilmadi", show_alert=True)
        return
    await callback.message.edit_text(
        f"<b>{cat.emoji} {cat.name}</b> kategoriyasini o'chirasizmi?\n"
        "(Bu kategoriyadagi amallar o'chmaydi, faqat belgisi yo'qoladi.)",
        reply_markup=confirm_delete_kb(category_id),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("delcat_yes:"))
async def do_delete(callback: CallbackQuery, session, user: User) -> None:
    category_id = int(callback.data.split(":", 1)[1])
    await delete_category(session, user.id, category_id)
    text, kb = await _render_list(session, user)
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer("O'chirildi ✅")


@router.callback_query(F.data == "delcat_no")
async def cancel_delete(callback: CallbackQuery, session, user: User) -> None:
    text, kb = await _render_list(session, user)
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


# --- Add -------------------------------------------------------------------


@router.callback_query(F.data.startswith("addcat:"))
async def start_add(callback: CallbackQuery, state: FSMContext) -> None:
    ttype = callback.data.split(":", 1)[1]
    await state.set_state(AddCategory.name)
    await state.update_data(ttype=ttype)
    label = "kirim" if ttype == "income" else "chiqim"
    await callback.message.edit_text(
        f"➕ Yangi <b>{label}</b> kategoriyasi nomini yuboring.\n"
        "Boshiga emoji qo'shsangiz bo'ladi, masalan: <code>🎓 Ta'lim</code>"
    )
    await callback.answer()


@router.message(AddCategory.name)
async def got_name(
    message: Message, state: FSMContext, session, user: User
) -> None:
    data = await state.get_data()
    await state.clear()
    ttype = TxType(data["ttype"])

    raw = (message.text or "").strip()
    if not raw:
        await message.answer("Bo'sh nom bo'lmaydi.", reply_markup=main_menu())
        return

    parts = raw.split(maxsplit=1)
    if len(parts) == 2 and not parts[0].isalnum():
        emoji, name = parts[0], parts[1]
    else:
        emoji, name = "📁", raw
    name = name[:64]

    await add_category(session, user.id, name, ttype, emoji)
    text, kb = await _render_list(session, user)
    await message.answer(f"✅ <b>{emoji} {name}</b> qo'shildi.")
    await message.answer(text, reply_markup=kb)
