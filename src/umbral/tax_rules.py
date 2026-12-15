"""Reglas fiscales del mecenazgo (Ley 49/2002) para el simulador orientativo (R10) y el modelo 182 (R11).

Fuente verificada: texto consolidado de la Ley 49/2002 en el BOE (BOE-A-2002-25039), con la redacción
del Real Decreto-ley 6/2023, de 19 de diciembre (art. 129), en vigor desde el 1 de enero de 2024:

* Art. 19 (IRPF): primeros 250 € de la base de deducción al 80 %; el resto al 40 %, o al 45 % si en los
  dos períodos impositivos inmediatos anteriores se donó a la misma entidad y el importe de este ejercicio
  y el del anterior es igual o superior, en cada uno, al del ejercicio inmediato anterior.
  Apartado 2: la base computa para el límite del art. 69.1 de la Ley 35/2006 del IRPF: la base de la
  deducción por donativos (art. 68.3 LIRPF) no puede exceder del 10 % de la base liquidable (límite propio,
  separado del de la deducción del art. 68.5). Ni el art. 19 ni los arts. 68.3 y 69 de la LIRPF prevén
  aplicar el exceso en ejercicios siguientes (a diferencia del art. 20 para Sociedades).
* Art. 20 (Impuesto sobre Sociedades): 40 % de la base, 50 % con la misma condición de recurrencia.
  La base no puede exceder del 15 % de la base imponible; el exceso puede aplicarse en los 10 años siguientes.
* Art. 22: la Ley de Presupuestos puede elevar hasta 5 puntos porcentajes y límites para actividades
  prioritarias de mecenazgo. NO se modela: el simulador asume donativos no prioritarios (clave A del 182).

No se simulan ejercicios anteriores a 2024 (porcentajes y tramo distintos) ni deducciones autonómicas.
"""

from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal

SUPPORTED_YEARS = (2024, 2025, 2026)

IRPF_FIRST_TRANCHE_CENTS = 25_000
IRPF_FIRST_RATE = Decimal("80")
IRPF_REST_RATE = Decimal("40")
IRPF_REST_RATE_RECURRENT = Decimal("45")
IRPF_LIMIT_PCT = Decimal("10")  # % de la base liquidable (art. 69.1 LIRPF)

IS_RATE = Decimal("40")
IS_RATE_RECURRENT = Decimal("50")
IS_LIMIT_PCT = Decimal("15")  # % de la base imponible (art. 20.2 Ley 49/2002)
IS_CARRY_FORWARD_YEARS = 10

REGIMES = {"irpf": "Persona física (IRPF)", "is": "Persona jurídica (Impuesto sobre Sociedades)"}


class UnsupportedYear(ValueError):
    pass


def percent_of(cents, rate):
    """Porcentaje de un importe en céntimos, redondeado al céntimo (mitad hacia arriba)."""
    return int((Decimal(cents) * rate / 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def is_recurrent(totals_by_year, year):
    """Condición de recurrencia de los arts. 19 y 20 a partir de los totales donados a la entidad por ejercicio.

    Exige donaciones en los dos ejercicios anteriores y que cada año sea igual o superior al inmediato anterior:
    importe(año) ≥ importe(año − 1) ≥ importe(año − 2) > 0.
    """
    current = totals_by_year.get(year, 0)
    previous = totals_by_year.get(year - 1, 0)
    before = totals_by_year.get(year - 2, 0)
    return before > 0 and previous >= before and current >= previous and current > 0


@dataclass
class Simulation:
    regime: str
    year: int
    donation_cents: int
    recurrent: bool
    limit_base_cents: int | None
    base_cents: int = 0
    limit_cents: int | None = None
    excess_cents: int = 0
    lines: list = field(default_factory=list)  # (concepto, base, porcentaje, deducción)
    deduction_cents: int = 0
    notes: list = field(default_factory=list)

    @property
    def effective_cost_cents(self):
        return self.donation_cents - self.deduction_cents


def simulate(regime, year, donation_cents, recurrent=False, limit_base_cents=None):
    """Deducción estimada de una donación en dinero a una entidad de la Ley 49/2002 (no prioritaria).

    `limit_base_cents` es la base liquidable (IRPF) o la base imponible (IS); si se omite, no se aplica el límite.
    """
    if year not in SUPPORTED_YEARS:
        raise UnsupportedYear(
            f"El simulador solo cubre los ejercicios {SUPPORTED_YEARS[0]}–{SUPPORTED_YEARS[-1]} "
            "(redacción vigente desde el 1 de enero de 2024).")
    if regime not in REGIMES:
        raise ValueError("Régimen desconocido.")
    if donation_cents <= 0:
        raise ValueError("El importe debe ser mayor que 0.")

    sim = Simulation(regime, year, donation_cents, recurrent, limit_base_cents)
    limit_pct = IRPF_LIMIT_PCT if regime == "irpf" else IS_LIMIT_PCT
    base = donation_cents
    if limit_base_cents is not None:
        sim.limit_cents = percent_of(limit_base_cents, limit_pct)
        if base > sim.limit_cents:
            sim.excess_cents = base - sim.limit_cents
            base = sim.limit_cents
    sim.base_cents = base

    if regime == "irpf":
        first = min(base, IRPF_FIRST_TRANCHE_CENTS)
        rest = base - first
        rest_rate = IRPF_REST_RATE_RECURRENT if recurrent else IRPF_REST_RATE
        sim.lines.append(("Primeros 250 € de la base", first, IRPF_FIRST_RATE, percent_of(first, IRPF_FIRST_RATE)))
        if rest:
            label = "Resto de la base" + (" (donante recurrente)" if recurrent else "")
            sim.lines.append((label, rest, rest_rate, percent_of(rest, rest_rate)))
        sim.notes.append("Art. 19 de la Ley 49/2002. Deducción en la cuota íntegra del IRPF.")
        if limit_base_cents is not None:
            sim.notes.append("Límite: 10 % de la base liquidable (art. 69.1 de la Ley 35/2006), común a todos los "
                             "donativos del art. 68.3 de esa ley. El simulador solo considera esta donación.")
            if sim.excess_cents:
                sim.notes.append("En el IRPF, la parte de la base que supera el límite no genera deducción: ni el "
                                 "art. 19 de la Ley 49/2002 ni los arts. 68.3 y 69 de la Ley 35/2006 prevén "
                                 "aplicarla en ejercicios siguientes.")
        else:
            sim.notes.append("No se ha aplicado el límite del 10 % de la base liquidable porque no se ha indicado.")
    else:
        rate = IS_RATE_RECURRENT if recurrent else IS_RATE
        label = "Base de la deducción" + (" (donante recurrente)" if recurrent else "")
        sim.lines.append((label, base, rate, percent_of(base, rate)))
        sim.notes.append("Art. 20 de la Ley 49/2002. Deducción en la cuota íntegra del Impuesto sobre Sociedades.")
        if limit_base_cents is not None:
            sim.notes.append("Límite: 15 % de la base imponible (art. 20.2).")
            if sim.excess_cents:
                sim.notes.append(f"El exceso sobre el límite puede aplicarse en los {IS_CARRY_FORWARD_YEARS} "
                                 "períodos impositivos siguientes (no incluido en este cálculo).")
        else:
            sim.notes.append("No se ha aplicado el límite del 15 % de la base imponible porque no se ha indicado.")
        sim.notes.append("Las cantidades que no puedan deducirse por insuficiencia de cuota pueden aplicarse en los "
                         f"{IS_CARRY_FORWARD_YEARS} años siguientes.")

    sim.deduction_cents = sum(line[3] for line in sim.lines)
    sim.notes.append("Se asume un donativo no incluido en actividades prioritarias de mecenazgo y no se incluyen "
                     "deducciones autonómicas.")
    return sim


def model_182_rate(kind, recurrent):
    """Porcentaje de deducción a consignar en el registro de tipo 2 del modelo 182 (clave A).

    Para personas físicas (IRPF) es el que corresponde a la parte de la base que excede de 250 €.
    """
    if kind == "fisica":
        return IRPF_REST_RATE_RECURRENT if recurrent else IRPF_REST_RATE
    return IS_RATE_RECURRENT if recurrent else IS_RATE
