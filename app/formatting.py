"""Вспомогательные функции форматирования."""

import html
from datetime import datetime


def h(text: str) -> str:
    """Экранирует текст для безопасной вставки в HTML-сообщение Telegram."""
    return html.escape(text)


def format_short_datetime(iso_string: str) -> str:
    """ISO8601 → короткий вид 'ДД.ММ.ГГГГ ЧЧ:ММ' для списка задач."""
    try:
        dt = datetime.fromisoformat(iso_string)
    except ValueError:
        return iso_string
    return dt.strftime("%d.%m.%Y %H:%M")
