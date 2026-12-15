"""Exportación AUXILIAR para preparar el modelo 182 (R11). No es el fichero oficial de presentación.

Los campos y sus reglas siguen el diseño de registro de la AEAT «Modelo 182. Ejercicio 2025»,
registro de tipo 2 (declarado), clave A (donativos de la Ley 49/2002 no prioritarios):

    18-26  NIF del declarado (ajustado a la derecha, relleno con ceros)
    36-75  Apellidos y nombre o razón social (40 posiciones; personas físicas: primer apellido,
           segundo apellido y nombre, en mayúsculas y sin vocales acentuadas)
    76-77  Código de provincia (dos dígitos)
    78     Clave («A»)
    79-83  % de deducción (3 enteros + 2 decimales)
    84-96  Importe anual (11 enteros + 2 decimales, sin signo ni coma)
    105    Naturaleza del declarado (F física, J jurídica)
    132    Recurrencia de donativos (1 sí, 2 no)

Lo que NO hace, y por qué no es presentable tal cual:
* No genera el registro de tipo 1 (declarante): requiere el número identificativo de la declaración que
  asigna la AEAT, teléfono y persona de contacto, que la aplicación no guarda.
* No se ha validado contra los servicios de la AEAT.
* El nombre de las personas físicas se guarda como «Nombre Apellidos»: el orden debe revisarse.
"""

import unicodedata
from dataclasses import dataclass, field

from .tax_rules import IRPF_FIRST_RATE, IRPF_FIRST_TRANCHE_CENTS, is_recurrent, model_182_rate
from .validators import is_valid_cif, is_valid_dni, is_valid_nie

KEY = "A"
NAME_LENGTH = 40
CSV_COLUMNS = (
    "ejercicio", "nif_declarante", "nif_declarado", "apellidos_nombre_razon_social", "codigo_provincia", "clave",
    "porcentaje_deduccion", "importe", "en_especie", "naturaleza_declarado", "recurrencia", "num_donaciones",
)
AUXILIARY_NOTICE = ("EXPORTACION AUXILIAR PARA PREPARAR EL MODELO 182. NO ES EL FICHERO OFICIAL DE PRESENTACION "
                    "NI HA SIDO VALIDADA POR LA AEAT. DATOS FICTICIOS DE DEMOSTRACION.")


@dataclass
class Record:
    donor_id: int
    nif: str
    name: str
    province_code: str
    rate: str
    amount_cents: int
    nature: str
    recurrence: str
    donation_count: int
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)

    @property
    def amount_field(self):
        """Posiciones 84-96: 13 dígitos, los dos últimos son céntimos."""
        return f"{self.amount_cents:013d}"


def normalize_name(name):
    """Mayúsculas, sin vocales acentuadas ni caracteres especiales (se conservan Ñ y Ç)."""
    out = []
    for ch in name.upper():
        if ch in "ÑÇ":
            out.append(ch)
            continue
        base = unicodedata.normalize("NFD", ch)[0]
        out.append(base if base.isalnum() or base == " " else " ")
    return " ".join("".join(out).split())


def rate_field(rate):
    """Posiciones 79-83: 40 → «04000»."""
    whole = int(rate)
    decimals = int(round((rate - whole) * 100))
    return f"{whole:03d}{decimals:02d}"


def build_record(donor, year, totals_by_year):
    amount = totals_by_year.get(year, 0)
    recurrent = is_recurrent(totals_by_year, year)
    record = Record(
        donor_id=donor["id"], nif=donor["nif"], name=normalize_name(donor["name"]),
        province_code=(donor["postal_code"] or "")[:2], rate="", amount_cents=amount,
        nature="F" if donor["kind"] == "fisica" else "J", recurrence="1" if recurrent else "2",
        donation_count=0,
    )
    if donor["kind"] == "fisica" and amount <= IRPF_FIRST_TRANCHE_CENTS:
        record.rate = rate_field(IRPF_FIRST_RATE)
        record.warnings.append("Base de 250 € o menos: se consigna el 80 % del art. 19. Confirma este criterio "
                               "con la ayuda del modelo 182 antes de presentar.")
    else:
        record.rate = rate_field(model_182_rate(donor["kind"], recurrent))

    valid_nif = (is_valid_dni(donor["nif"]) or is_valid_nie(donor["nif"])) if donor["kind"] == "fisica" \
        else is_valid_cif(donor["nif"])
    if not valid_nif:
        record.errors.append("NIF del declarado no válido.")
    if not record.name:
        record.errors.append("Falta el nombre o la razón social.")
    if len(record.name) > NAME_LENGTH:
        record.warnings.append(f"El nombre supera {NAME_LENGTH} caracteres y se recortará en el fichero oficial.")
    if not (record.province_code.isdigit() and 1 <= int(record.province_code) <= 52):
        record.errors.append("Código postal sin código de provincia válido (01-52).")
    if amount <= 0:
        record.errors.append("No hay importe donado en el ejercicio.")
    if donor["kind"] == "fisica":
        record.warnings.append("Comprueba el orden: primer apellido, segundo apellido y nombre.")
    return record


def validate_declarant(entity):
    errors = []
    if not is_valid_cif(entity["nif"] or ""):
        errors.append("El NIF de la entidad declarante no es válido.")
    if not entity["law_49_2002"]:
        errors.append("La entidad no consta como acogida a la Ley 49/2002 (claves A/B).")
    return errors


def csv_rows(records, year, entity_nif):
    yield (AUXILIARY_NOTICE,)
    yield CSV_COLUMNS
    for r in records:
        yield (str(year), entity_nif, r.nif, r.name, r.province_code, KEY, r.rate, r.amount_field, "",
               r.nature, r.recurrence, str(r.donation_count))
