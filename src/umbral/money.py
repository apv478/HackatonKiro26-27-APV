"""Importes en céntimos (int) y formato español."""


def format_eur(cents):
    """12345678 → «123.456,78 €»."""
    cents = int(cents or 0)
    sign = "-" if cents < 0 else ""
    euros, rest = divmod(abs(cents), 100)
    return f"{sign}{euros:,}".replace(",", ".") + f",{rest:02d} €"


def cents_to_input(cents):
    """Valor para rellenar un campo de formulario: 5000 → «50,00»."""
    euros, rest = divmod(int(cents), 100)
    return f"{euros},{rest:02d}"
