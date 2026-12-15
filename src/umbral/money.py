"""Importes en céntimos (int) y formato español."""


def format_eur(cents):
    """12345678 → «123.456,78 €»."""
    cents = int(cents or 0)
    sign = "-" if cents < 0 else ""
    euros, rest = divmod(abs(cents), 100)
    return f"{sign}{euros:,}".replace(",", ".") + f",{rest:02d} €"
