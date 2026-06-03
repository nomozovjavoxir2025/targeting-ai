"""/start, /help and the main-menu entry points."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.database.models import User
from bot.keyboards.menus import BTN_HELP, main_menu

router = Router(name="start")

WELCOME = (
    "👋 Assalomu alaykum, <b>{name}</b>!\n\n"
    "Men <b>hisobchi bot</b>man — kirim va chiqimlaringizni yuritishda yordam beraman.\n\n"
    "<b>Tez yozuv:</b> shunchaki yuboring\n"
    "• <code>+50000 oylik</code> — kirim\n"
    "• <code>-12000 taksi</code> — chiqim\n\n"
    "Yoki pastdagi tugmalardan foydalaning."
)

HELP = (
    "ℹ️ <b>Qanday ishlataman?</b>\n\n"
    "<b>1. Tez yozuv</b> — istalgan paytda yuboring:\n"
    "• <code>+50000 oylik</code> yoki <code>+50000</code> — kirim\n"
    "• <code>-12000 taksi</code> — chiqim\n\n"
    "<b>2. Tugmalar orqali:</b>\n"
    "• ➕ Kirim / ➖ Chiqim — qadam-baqadam qo'shish\n"
    "• 📊 Hisobot — bugun / hafta / oy / hammasi bo'yicha balans\n"
    "• 🏷 Kategoriyalar — qo'shish va o'chirish\n"
    "• 📤 Eksport — barcha amallarni CSV faylda olish\n\n"
    "Har bir foydalanuvchining hisobi alohida saqlanadi."
)


@router.message(CommandStart())
async def cmd_start(message: Message, user: User, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        WELCOME.format(name=user.full_name), reply_markup=main_menu()
    )


@router.message(Command("help"))
@router.message(F.text == BTN_HELP)
async def cmd_help(message: Message) -> None:
    await message.answer(HELP, reply_markup=main_menu())


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Bekor qilindi.", reply_markup=main_menu())
