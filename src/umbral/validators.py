"""Validación de entradas (R1.2, R2.2, R3.2, R3.3). Sin dependencias de Flask."""

import re
from datetime import date
from decimal import Decimal, InvalidOperation

DNI_LETTERS = "TRWAGMYFPDXBNJZSQVHLCKE"
CIF_CONTROL_LETTERS = "JABCDEFGHI"
CIF_ORG_LETTERS = "ABCDEFGHJNPQRSUVW"
CIF_LETTER_CONTROL_ONLY = "NPQRSW"
CIF_DIGIT_CONTROL_ONLY = "ABEH"

MAX_AMOUNT_CENTS = 100_000_000  # 1.000.000,00 €

PAYMENT_METHODS = {
    "transferencia": "Transferencia bancaria",
    "domiciliacion": "Domiciliación bancaria",
    "tarjeta": "Tarjeta",
    "bizum": "Bizum",
    "efectivo": "Efectivo",
}

DONOR_KINDS = {"fisica": "Persona física", "juridica": "Persona jurídica"}


class ValidationError(ValueError):
    pass


def normalize_nif(value):
    return re.sub(r"[\s\-.]", "", (value or "")).upper()


def is_valid_dni(nif):
    m = re.fullmatch(r"(\d{8})([A-Z])", nif)
    return bool(m) and DNI_LETTERS[int(m.group(1)) % 23] == m.group(2)


def is_valid_nie(nif):
    m = re.fullmatch(r"([XYZ])(\d{7})([A-Z])", nif)
    if not m:
        return False
    number = int(str("XYZ".index(m.group(1))) + m.group(2))
    return DNI_LETTERS[number % 23] == m.group(3)


def is_valid_cif(nif):
    m = re.fullmatch(r"([A-Z])(\d{7})([0-9A-J])", nif)
    if not m or m.group(1) not in CIF_ORG_LETTERS:
        return False
    org, digits, control = m.groups()
    total = 0
    for i, ch in enumerate(digits):
        n = int(ch)
        if i % 2 == 0:
            n *= 2
            total += n // 10 + n % 10
        else:
            total += n
    check = (10 - total % 10) % 10
    letter = CIF_CONTROL_LETTERS[check]
    if org in CIF_LETTER_CONTROL_ONLY:
        return control == letter
    if org in CIF_DIGIT_CONTROL_ONLY:
        return control == str(check)
    return control in (str(check), letter)


def validate_nif(value, kind):
    """Devuelve el NIF normalizado o lanza ValidationError con un mensaje comprensible."""
    nif = normalize_nif(value)
    if not nif:
        raise ValidationError("Escribe el NIF.")
    if kind == "fisica":
        if is_valid_dni(nif) or is_valid_nie(nif):
            return nif
        if re.fullmatch(r"\d{8}[A-Z]|[XYZ]\d{7}[A-Z]", nif):
            raise ValidationError("La letra del NIF no es correcta. Revisa el número.")
        raise ValidationError("Escribe un DNI (8 cifras y una letra) o un NIE (X, Y o Z, 7 cifras y una letra).")
    if is_valid_cif(nif):
        return nif
    if re.fullmatch(r"[A-Z]\d{7}[0-9A-J]", nif):
        raise ValidationError("El carácter de control del NIF no es correcto. Revisa el número.")
    raise ValidationError("Escribe un NIF de entidad: una letra, 7 cifras y un carácter de control (por ejemplo, B99000010).")


def mask_nif(nif):
    """NIF parcialmente oculto para listados: ****0001C."""
    nif = nif or ""
    return "*" * max(len(nif) - 5, 0) + nif[-5:]


def clean_text(value, *, label, max_len=120, required=True):
    text = re.sub(r"\s+", " ", (value or "")).strip()
    if required and not text:
        raise ValidationError(f"Escribe {label}.")
    if len(text) > max_len:
        raise ValidationError(f"{label[0].upper() + label[1:]} no puede tener más de {max_len} caracteres.")
    return text


def validate_postal_code(value):
    code = (value or "").strip()
    if not re.fullmatch(r"\d{5}", code):
        raise ValidationError("El código postal debe tener 5 cifras.")
    if not 1 <= int(code[:2]) <= 52:
        raise ValidationError("El código postal no corresponde a ninguna provincia española.")
    return code


def parse_amount(value):
    """Texto en euros («1.234,56», «50», «50.5») → céntimos (int). Nunca float."""
    text = (value or "").strip().replace("€", "").replace(" ", "")
    if not text:
        raise ValidationError("Escribe el importe.")
    if "," in text:
        text = text.replace(".", "").replace(",", ".")
    elif text.count(".") > 1 or re.fullmatch(r"\d{1,3}(\.\d{3})+", text):
        text = text.replace(".", "")
    try:
        amount = Decimal(text)
    except InvalidOperation:
        raise ValidationError("El importe debe ser un número, por ejemplo 50 o 1.250,75.") from None
    if not amount.is_finite():
        raise ValidationError("El importe debe ser un número, por ejemplo 50 o 1.250,75.")
    if amount.as_tuple().exponent < -2:
        raise ValidationError("El importe no puede tener más de dos decimales.")
    cents = int(amount * 100)
    if cents <= 0:
        raise ValidationError("El importe debe ser mayor que 0 €.")
    if cents > MAX_AMOUNT_CENTS:
        raise ValidationError("El importe no puede superar 1.000.000,00 €.")
    return cents


def parse_date(value, *, today=None):
    today = today or date.today()
    try:
        parsed = date.fromisoformat((value or "").strip())
    except ValueError:
        raise ValidationError("Escribe una fecha válida (día, mes y año).") from None
    if parsed > today:
        raise ValidationError("La fecha no puede ser posterior a hoy.")
    if parsed.year < 2000:
        raise ValidationError("La fecha debe ser del año 2000 o posterior.")
    return parsed


def validate_choice(value, choices, *, label):
    if value not in choices:
        raise ValidationError(f"Elige {label}.")
    return value


def parse_plan_date(value, *, label="la fecha"):
    """Fecha de una recurrencia: puede ser futura (hasta 5 años), a diferencia de una donación recibida."""
    try:
        parsed = date.fromisoformat((value or "").strip())
    except ValueError:
        raise ValidationError(f"Escribe {label} con día, mes y año.") from None
    if parsed.year < 2000 or parsed > date.today().replace(year=date.today().year + 5):
        raise ValidationError(f"{label[0].upper() + label[1:]} debe estar entre el año 2000 y dentro de cinco años.")
    return parsed


class Form:
    """Acumula datos limpios y errores por campo."""

    def __init__(self, raw):
        self.raw = raw
        self.data = {}
        self.errors = {}

    def field(self, name, fn, *args, **kwargs):
        try:
            self.data[name] = fn(self.raw.get(name), *args, **kwargs)
        except ValidationError as exc:
            self.errors[name] = str(exc)
        return self

    @property
    def ok(self):
        return not self.errors


def donor_form(raw):
    form = Form(raw)
    form.field("kind", validate_choice, DONOR_KINDS, label="el tipo de donante")
    kind = form.data.get("kind", "fisica")
    form.field("name", clean_text, label="el nombre y apellidos o la razón social", max_len=150)
    form.field("nif", validate_nif, kind)
    form.field("address", clean_text, label="la dirección", max_len=150)
    form.field("postal_code", validate_postal_code)
    form.field("city", clean_text, label="el municipio", max_len=80)
    form.field("province", clean_text, label="la provincia", max_len=80)
    return form


def entity_form(raw):
    form = Form(raw)
    form.field("name", clean_text, label="la denominación", max_len=150)
    form.field("nif", validate_nif, "juridica")
    form.field("address", clean_text, label="la dirección", max_len=150)
    form.field("postal_code", validate_postal_code)
    form.field("city", clean_text, label="el municipio", max_len=80)
    form.field("province", clean_text, label="la provincia", max_len=80)
    form.field("signer_name", clean_text, label="el nombre de quien firma", max_len=120)
    form.field("signer_role", clean_text, label="el cargo de quien firma", max_len=120)
    form.data["law_49_2002"] = 1 if raw.get("law_49_2002") == "1" else 0
    form.data["beneficiary_art16"] = 1 if raw.get("beneficiary_art16") == "1" else 0
    return form


def recurring_form(raw, frequencies):
    form = Form(raw)
    try:
        form.data["donor_id"] = int(raw.get("donor_id") or "")
    except ValueError:
        form.errors["donor_id"] = "Elige la persona o entidad donante."
    try:
        form.data["amount_cents"] = parse_amount(raw.get("amount"))
    except ValidationError as exc:
        form.errors["amount"] = str(exc)
    form.field("frequency", validate_choice, frequencies, label="la periodicidad")
    form.field("start_date", parse_plan_date, label="la fecha de inicio")
    if (raw.get("end_date") or "").strip():
        form.field("end_date", parse_plan_date, label="la fecha de finalización")
        start, end = form.data.get("start_date"), form.data.get("end_date")
        if start and end and end < start:
            form.errors["end_date"] = "La fecha de finalización no puede ser anterior a la de inicio."
    else:
        form.data["end_date"] = None
    form.field("payment_method", validate_choice, PAYMENT_METHODS, label="la forma de pago")
    form.field("purpose", clean_text, label="el destino de la donación", max_len=200)
    return form


def donation_form(raw, *, today=None):
    form = Form(raw)
    try:
        form.data["donor_id"] = int(raw.get("donor_id") or "")
    except ValueError:
        form.errors["donor_id"] = "Elige la persona o entidad donante."
    form.field("date", parse_date, today=today)
    try:
        form.data["amount_cents"] = parse_amount(raw.get("amount"))
    except ValidationError as exc:
        form.errors["amount"] = str(exc)
    form.field("payment_method", validate_choice, PAYMENT_METHODS, label="la forma de pago")
    form.field("purpose", clean_text, label="el destino de la donación", max_len=200)
    return form
