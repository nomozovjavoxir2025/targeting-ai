# 🤖 Telegram Hisobchi Bot

Jamoa uchun mo'ljallangan **buxgalteriya / hisob-kitob** boti. Har bir
foydalanuvchi kirim va chiqimlarini yuritadi, hisobotlarini ko'radi va
ma'lumotlarini CSV ko'rinishida eksport qiladi. Har bir foydalanuvchining
hisobi **alohida** saqlanadi.

> **Stack:** Python 3.12 · [aiogram 3](https://docs.aiogram.dev) · SQLAlchemy 2 (async) · PostgreSQL

## ✨ Imkoniyatlar

- ➕➖ **Kirim / chiqim** qo'shish — ikki usulda:
  - **Tez yozuv:** `+50000 oylik`, `-12000 taksi`, `+25000`
  - **Tugmalar orqali:** summa → kategoriya → izoh
- 🏷 **Kategoriyalar** — har bir foydalanuvchiga standart kategoriyalar
  yaratiladi; o'zi qo'shishi/o'chirishi mumkin (emoji bilan)
- 📊 **Hisobot** — bugun / hafta / oy / umumiy bo'yicha balans va kategoriyalar kesimi
- 📤 **Eksport** — barcha amallar `UTF-8` CSV (Excel ochadi) faylida
- 👥 **Ko'p foydalanuvchili** — bitta bot butun jamoaga xizmat qiladi, ma'lumotlar foydalanuvchi bo'yicha izolyatsiya qilingan

## 🚀 Ishga tushirish

### 1. Bot tokenini oling
Telegramda [@BotFather](https://t.me/BotFather) → `/newbot` → tokenni nusxalang.

### 2. Sozlamalar
```bash
cp .env.example .env
# .env faylida BOT_TOKEN va DB_* qiymatlarni to'ldiring
```

### 3a. Docker bilan (tavsiya etiladi)
PostgreSQL + bot bitta buyruq bilan:
```bash
docker compose up -d --build
```

### 3b. Qo'lda (lokal Python)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# PostgreSQL ishlab turgani va .env to'ldirilganiga ishonch hosil qiling
python -m bot.main
```

Jadvallar birinchi ishga tushishda avtomatik yaratiladi.

## 🗂 Loyiha tuzilishi

```
bot/
├── main.py              # kirish nuqtasi, dispatcher
├── config.py            # .env dan sozlamalar
├── database/
│   ├── models.py        # User, Category, Transaction
│   ├── engine.py        # async engine + init_db
│   └── repo.py          # ma'lumotlar bilan ishlash funksiyalari
├── handlers/            # start, transactions, reports, categories, export
├── keyboards/menus.py   # reply va inline tugmalar
├── middlewares/db.py    # har so'rovga DB sessiya + user
├── states/forms.py      # FSM holatlari
└── utils/formatting.py  # summa parsing, pul/sana formatlash
```

## 💬 Foydalanish

| Amal | Misol |
|------|-------|
| Kirim qo'shish | `+50000 oylik` |
| Chiqim qo'shish | `-12000 taksi` |
| Izohsiz summa | `+25000` |
| Asosiy menyu | `/start` |
| Yordam | `/help` |

## 📋 Buyruqlar
- `/start` — botni ishga tushirish va asosiy menyu
- `/help` — qisqacha qo'llanma
- `/cancel` — joriy amalni bekor qilish
