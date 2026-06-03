"""Reply and inline keyboards used across the bot."""
from __future__ import annotations

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from bot.database.models import Category, TxType

# --- Main reply menu -------------------------------------------------------

BTN_INCOME = "➕ Kirim"
BTN_EXPENSE = "➖ Chiqim"
BTN_REPORT = "📊 Hisobot"
BTN_CATEGORIES = "🏷 Kategoriyalar"
BTN_EXPORT = "📤 Eksport"
BTN_HELP = "ℹ️ Yordam"


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_INCOME), KeyboardButton(text=BTN_EXPENSE)],
            [KeyboardButton(text=BTN_REPORT), KeyboardButton(text=BTN_CATEGORIES)],
            [KeyboardButton(text=BTN_EXPORT), KeyboardButton(text=BTN_HELP)],
        ],
        resize_keyboard=True,
        input_field_placeholder="Masalan: +50000 oylik yoki -12000 taksi",
    )


# --- Category pickers ------------------------------------------------------


def categories_kb(categories: list[Category]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for cat in categories:
        builder.button(
            text=f"{cat.emoji} {cat.name}", callback_data=f"pick_cat:{cat.id}"
        )
    builder.button(text="⏭ Kategoriyasiz", callback_data="pick_cat:0")
    builder.button(text="❌ Bekor qilish", callback_data="cancel")
    builder.adjust(2)
    return builder.as_markup()


def skip_note_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="⏭ Izohsiz saqlash", callback_data="skip_note"),
                InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel"),
            ]
        ]
    )


# --- Report period picker --------------------------------------------------


def report_periods_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="📅 Bugun", callback_data="report:today")
    builder.button(text="🗓 Hafta", callback_data="report:week")
    builder.button(text="📆 Oy", callback_data="report:month")
    builder.button(text="∞ Hammasi", callback_data="report:all")
    builder.adjust(2)
    return builder.as_markup()


# --- Categories management -------------------------------------------------


def manage_categories_kb(categories: list[Category]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for cat in categories:
        mark = "🟢" if cat.type == TxType.income else "🔴"
        builder.button(
            text=f"{mark} {cat.emoji} {cat.name}",
            callback_data=f"delcat:{cat.id}",
        )
    builder.button(text="➕ Yangi (kirim)", callback_data="addcat:income")
    builder.button(text="➕ Yangi (chiqim)", callback_data="addcat:expense")
    builder.adjust(1)
    return builder.as_markup()


def confirm_delete_kb(category_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🗑 Ha, o'chirish",
                    callback_data=f"delcat_yes:{category_id}",
                ),
                InlineKeyboardButton(text="↩️ Orqaga", callback_data="delcat_no"),
            ]
        ]
    )
