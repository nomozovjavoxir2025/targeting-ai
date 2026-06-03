"""Helpers for parsing user input and formatting money/dates."""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation

# Matches quick-entry messages like "+50000 oylik", "-12 500 taksi", "25000".
_QUICK_RE = re.compile(
    r"^\s*(?P<sign>[+-])?\s*(?P<amount>[\d\s.,]+)(?P<note>.*)$"
)


def parse_amount(text: str) -> Decimal | None:
    """Parse a human-typed amount ("12 500", "12.500,50") into a Decimal."""
    cleaned = text.strip().replace(" ", "")
    if not cleaned:
        return None
    # Treat a comma as the decimal separator only when it is the last separator.
    if "," in cleaned and "." in cleaned:
        cleaned = cleaned.replace(".", "").replace(",", ".")
    elif "," in cleaned:
        cleaned = cleaned.replace(",", ".")
    try:
        value = Decimal(cleaned)
    except InvalidOperation:
        return None
    if value <= 0:
        return None
    return value


def parse_quick_entry(text: str) -> tuple[str | None, Decimal | None, str | None]:
    """Parse a free-text quick entry.

    Returns ``(sign, amount, note)`` where sign is "+", "-" or ``None``.
    """
    match = _QUICK_RE.match(text)
    if not match:
        return None, None, None
    amount = parse_amount(match.group("amount"))
    if amount is None:
        return None, None, None
    note = match.group("note").strip() or None
    return match.group("sign"), amount, note


def format_money(amount: Decimal, currency: str) -> str:
    """Format 1234567.5 -> "1 234 567.50 so'm"."""
    quantized = amount.quantize(Decimal("0.01"))
    whole, _, frac = f"{quantized:.2f}".partition(".")
    sign = "-" if whole.startswith("-") else ""
    whole = whole.lstrip("-")
    grouped = f"{int(whole):,}".replace(",", " ")
    body = grouped if frac == "00" else f"{grouped}.{frac}"
    return f"{sign}{body} {currency}"


def day_start(now: datetime | None = None) -> datetime:
    now = now or datetime.now(timezone.utc)
    return now.replace(hour=0, minute=0, second=0, microsecond=0)


def week_start(now: datetime | None = None) -> datetime:
    now = now or datetime.now(timezone.utc)
    start = day_start(now)
    return start - timedelta(days=start.weekday())


def month_start(now: datetime | None = None) -> datetime:
    now = now or datetime.now(timezone.utc)
    return day_start(now).replace(day=1)
