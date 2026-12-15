"""Fechas en formato largo español («15 de diciembre de 2026»)."""

from datetime import date

MONTHS_ES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
             "agosto", "septiembre", "octubre", "noviembre", "diciembre")


def long_date(value):
    """Acepta `date` o texto ISO (también `AAAA-MM-DD HH:MM:SS`, como guarda SQLite)."""
    if not value:
        return ""
    d = value if isinstance(value, date) else date.fromisoformat(str(value)[:10])
    return f"{d.day} de {MONTHS_ES[d.month - 1]} de {d.year}"
