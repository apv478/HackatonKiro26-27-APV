"""Composición del certificado de donativos (art. 24 Ley 49/2002). Ver .kiro/skills/certificado-ley-49-2002.

No depende de Flask ni de HTML: devuelve textos ya redactados que la plantilla solo pinta.
"""

from datetime import date

from .money import format_eur
from .validators import PAYMENT_METHODS

MONTHS_ES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
             "agosto", "septiembre", "octubre", "noviembre", "diciembre")

LAW = "Ley 49/2002, de 23 de diciembre, de régimen fiscal de las entidades sin fines lucrativos y de los incentivos fiscales al mecenazgo"

PAYMENT_PHRASES = {
    "transferencia": "mediante transferencia bancaria",
    "domiciliacion": "mediante domiciliación bancaria",
    "tarjeta": "con tarjeta",
    "bizum": "mediante Bizum",
    "efectivo": "en efectivo",
}

DEMO_NOTICE ="Documento de demostración generado con datos ficticios. No tiene validez fiscal."

_UNITS = ("cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince "
          "dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro "
          "veinticinco veintiséis veintisiete veintiocho veintinueve").split()
_TENS = {3: "treinta", 4: "cuarenta", 5: "cincuenta", 6: "sesenta", 7: "setenta", 8: "ochenta", 9: "noventa"}
_HUNDREDS = {2: "doscientos", 3: "trescientos", 4: "cuatrocientos", 5: "quinientos",
             6: "seiscientos", 7: "setecientos", 8: "ochocientos", 9: "novecientos"}


def number_to_words(n):
    """Número entero (0–1.000.000) en letras, en español."""
    if n < 30:
        return _UNITS[n]
    if n < 100:
        tens, unit = divmod(n, 10)
        return _TENS[tens] + ("" if unit == 0 else " y " + _UNITS[unit])
    if n < 1000:
        hundreds, rest = divmod(n, 100)
        head = "cien" if n == 100 else ("ciento" if hundreds == 1 else _HUNDREDS[hundreds])
        return head + ("" if rest == 0 else " " + number_to_words(rest))
    if n < 1_000_000:
        thousands, rest = divmod(n, 1000)
        head = "mil" if thousands == 1 else _apocope(number_to_words(thousands)) + " mil"
        return head + ("" if rest == 0 else " " + number_to_words(rest))
    if n == 1_000_000:
        return "un millón"
    raise ValueError("Importe fuera de rango")


def _apocope(words):
    if words.endswith("veintiuno"):
        return words[:-9] + "veintiún"
    if words.endswith("uno"):
        return words[:-3] + "un"
    return words


def amount_in_words(cents):
    euros, rest = divmod(int(cents), 100)
    text = _apocope(number_to_words(euros)) + (" euro" if euros == 1 else " euros")
    if euros == 1_000_000:
        text = "un millón de euros"
    if rest:
        text += " con " + _apocope(number_to_words(rest)) + (" céntimo" if rest == 1 else " céntimos")
    return text


def long_date(value):
    d = value if isinstance(value, date) else date.fromisoformat(str(value)[:10])
    return f"{d.day} de {MONTHS_ES[d.month - 1]} de {d.year}"


def missing_requirements(entity):
    """Motivos que impiden emitir certificados (R1.3). Lista vacía = se puede emitir."""
    reasons = []
    if not entity["law_49_2002"]:
        reasons.append("La entidad no consta como acogida al régimen fiscal especial de la Ley 49/2002.")
    if not entity["beneficiary_art16"]:
        reasons.append("La entidad no consta como beneficiaria del mecenazgo (artículo 16 de la Ley 49/2002).")
    for field, label in (("nif", "el NIF"), ("signer_name", "el nombre de quien firma"),
                         ("signer_role", "el cargo de quien firma")):
        if not (entity[field] or "").strip():
            reasons.append(f"Falta {label} en la ficha de la entidad.")
    return reasons


def _address(row):
    return f"{row['address']}, {row['postal_code']} {row['city']} ({row['province']})"


def build_certificate(entity, donor, donation, certificate):
    """Devuelve todos los textos del certificado (R4.1) a partir de filas de la base de datos."""
    amount = format_eur(donation["amount_cents"])
    donor_kind = "persona física" if donor["kind"] == "fisica" else "persona jurídica"
    return {
        "number": certificate["number"],
        "issued_on": long_date(certificate["issued_at"]),
        "title": "Certificado de donativo",
        "subtitle": "Artículo 24 de la Ley 49/2002",
        "intro": (f"{entity['signer_name']}, {entity['signer_role']} de {entity['name']}, "
                  f"con NIF {entity['nif']} y domicilio en {_address(entity)},"),
        "certifies": [
            # b) Mención expresa del art. 16
            (f"Que {entity['name']} es una entidad incluida entre las reguladas en el artículo 16 de la {LAW}, "
             "y está acogida al régimen fiscal especial previsto en su título II, por lo que es entidad "
             "beneficiaria del mecenazgo."),
            # a) Identificación del donante + c) fecha e importe
            (f"Que {donor['name']} ({donor_kind}), con NIF {donor['nif']} y domicilio fiscal en {_address(donor)}, "
             f"ha realizado una donación en dinero por importe de {amount} ({amount_in_words(donation['amount_cents'])}) "
             f"el día {long_date(donation['date'])}, {PAYMENT_PHRASES.get(donation['payment_method'], '')}".rstrip(", ") + "."),
            # e) Destino
            (f"Que la entidad destinará la donación a «{donation['purpose']}», en cumplimiento de su finalidad específica."),
            # f) Irrevocabilidad
            ("Que la donación tiene carácter irrevocable, sin perjuicio de lo establecido en las normas "
             "imperativas civiles que regulan la revocación de donaciones."),
        ],
        "closing": (f"Y para que conste a los efectos previstos en el artículo 24 de la Ley 49/2002, se expide el "
                    f"presente certificado en {entity['city']}, a {long_date(certificate['issued_at'])}."),
        "summary": [
            ("Entidad donataria", f"{entity['name']} · NIF {entity['nif']}"),
            ("Donante", f"{donor['name']} · NIF {donor['nif']}"),
            ("Fecha de la donación", long_date(donation["date"])),
            ("Importe", amount),
            ("Forma de pago", PAYMENT_METHODS.get(donation["payment_method"], donation["payment_method"])),
            ("Destino", donation["purpose"]),
        ],
        "amount": amount,
        "signer_name": entity["signer_name"],
        "signer_role": entity["signer_role"],
        "entity_name": entity["name"],
        "demo_notice": DEMO_NOTICE,
    }
