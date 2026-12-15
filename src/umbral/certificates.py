"""Composición del certificado de donativos (art. 24 Ley 49/2002). Ver .kiro/skills/certificado-ley-49-2002.

No depende de Flask ni de HTML: devuelve textos ya redactados que la plantilla solo pinta.
"""

from .dates import long_date
from .money import format_eur
from .validators import PAYMENT_METHODS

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


def _donor_identity(donor):
    kind = "persona física" if donor["kind"] == "fisica" else "persona jurídica"
    return f"{donor['name']} ({kind}), con NIF {donor['nif']} y domicilio fiscal en {_address(donor)}"


def _common(entity, certificate, title):
    """Partes idénticas en el certificado individual y en el anual."""
    return {
        "number": certificate["number"],
        "issued_on": long_date(certificate["issued_at"]),
        "title": title,
        "subtitle": "Artículo 24 de la Ley 49/2002",
        "intro": (f"{entity['signer_name']}, {entity['signer_role']} de {entity['name']}, "
                  f"con NIF {entity['nif']} y domicilio en {_address(entity)},"),
        "closing": (f"Y para que conste a los efectos previstos en el artículo 24 de la Ley 49/2002, se expide el "
                    f"presente certificado en {entity['city']}, a {long_date(certificate['issued_at'])}."),
        "signer_name": entity["signer_name"],
        "signer_role": entity["signer_role"],
        "entity_name": entity["name"],
        "demo_notice": DEMO_NOTICE,
    }


def _art16(entity):
    # Art. 24 b): mención expresa de que la entidad está incluida en el art. 16.
    return (f"Que {entity['name']} es una entidad incluida entre las reguladas en el artículo 16 de la {LAW}, "
            "y está acogida al régimen fiscal especial previsto en su título II, por lo que es entidad "
            "beneficiaria del mecenazgo.")


def _irrevocable(plural=False):
    # Art. 24 f): carácter irrevocable, con la salvedad legal de las normas civiles imperativas.
    subject = "Que las donaciones tienen" if plural else "Que la donación tiene"
    return (f"{subject} carácter irrevocable, sin perjuicio de lo establecido en las normas "
            "imperativas civiles que regulan la revocación de donaciones.")


def build_certificate(entity, donor, donation, certificate):
    """Devuelve todos los textos del certificado individual (R4.1) a partir de filas de la base de datos."""
    amount = format_eur(donation["amount_cents"])
    payment = PAYMENT_PHRASES.get(donation["payment_method"], "")
    return {
        **_common(entity, certificate, "Certificado de donativo"),
        "certifies": [
            _art16(entity),
            # a) identificación del donante · c) fecha e importe
            (f"Que {_donor_identity(donor)}, ha realizado una donación en dinero por importe de {amount} "
             f"({amount_in_words(donation['amount_cents'])}) el día {long_date(donation['date'])}"
             + (f", {payment}." if payment else ".")),
            # e) destino
            f"Que la entidad destinará la donación a «{donation['purpose']}», en cumplimiento de su finalidad específica.",
            _irrevocable(),
        ],
        "summary": [
            ("Entidad donataria", f"{entity['name']} · NIF {entity['nif']}"),
            ("Donante", f"{donor['name']} · NIF {donor['nif']}"),
            ("Fecha de la donación", long_date(donation["date"])),
            ("Importe", amount),
            ("Forma de pago", PAYMENT_METHODS.get(donation["payment_method"], donation["payment_method"])),
            ("Destino", donation["purpose"]),
        ],
        "breakdown": [],
        "amount": amount,
    }


def build_annual_certificate(entity, donor, donations, certificate, year):
    """Certificado anual (R8): todas las donaciones en dinero de un donante en un ejercicio.

    Contiene lo mismo que el individual (art. 24), con el importe total y un desglose por donación
    en el que figuran la fecha, el importe y el destino de cada una.
    """
    total = sum(d["amount_cents"] for d in donations)
    count = len(donations)
    purposes = sorted({d["purpose"] for d in donations})
    destination = (f"«{purposes[0]}»" if len(purposes) == 1
                   else "los destinos indicados para cada una en el desglose")
    return {
        **_common(entity, certificate, f"Certificado anual de donativos · ejercicio {year}"),
        "certifies": [
            _art16(entity),
            (f"Que {_donor_identity(donor)}, ha realizado durante el ejercicio {year} "
             f"{count} {'donación' if count == 1 else 'donaciones'} en dinero por un importe total de "
             f"{format_eur(total)} ({amount_in_words(total)}), en las fechas e importes que se detallan a continuación."),
            f"Que la entidad destinará las donaciones a {destination}, en cumplimiento de su finalidad específica.",
            _irrevocable(plural=count > 1),
        ],
        "summary": [
            ("Entidad donataria", f"{entity['name']} · NIF {entity['nif']}"),
            ("Donante", f"{donor['name']} · NIF {donor['nif']}"),
            ("Ejercicio", str(year)),
            ("Número de donaciones", str(count)),
            ("Importe total", format_eur(total)),
        ],
        "breakdown": [
            {"date": long_date(d["date"]), "amount": format_eur(d["amount_cents"]),
             "payment": PAYMENT_METHODS.get(d["payment_method"], d["payment_method"]), "purpose": d["purpose"]}
            for d in donations
        ],
        "amount": format_eur(total),
        "total_cents": total,
        "count": count,
    }
