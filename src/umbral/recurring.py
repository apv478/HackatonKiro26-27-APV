"""Reglas de las donaciones periódicas (R9). Sin Flask ni SQL.

Una recurrencia es un compromiso programado, no un cobro: la aplicación no realiza cargos.
Cada cuota vencida queda «pendiente de confirmar» hasta que alguien registra que el dinero
se ha recibido; solo entonces se crea una donación.
"""

import calendar
from datetime import date

FREQUENCIES = {
    "mensual": ("Mensual", 1),
    "trimestral": ("Trimestral", 3),
    "semestral": ("Semestral", 6),
    "anual": ("Anual", 12),
}

STATUSES = {"activa": "Activa", "pausada": "Pausada", "cancelada": "Cancelada"}

# Acción → (estados desde los que se permite, estado resultante). «cancelada» es definitivo.
TRANSITIONS = {
    "pausar": ({"activa"}, "pausada"),
    "reactivar": ({"pausada"}, "activa"),
    "cancelar": ({"activa", "pausada"}, "cancelada"),
}


def add_months(start, months):
    """Misma día del mes que `start`; si no existe (31 de febrero), el último día del mes."""
    month_index = start.month - 1 + months
    year, month = start.year + month_index // 12, month_index % 12 + 1
    day = min(start.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def occurrence_dates(start, frequency, until, end=None):
    """Fechas de cuota desde `start` hasta `until` (incluido) y, si existe, hasta `end`."""
    step = FREQUENCIES[frequency][1]
    limit = min(until, end) if end else until
    dates, n = [], 0
    while True:
        current = add_months(start, step * n)
        if current > limit:
            return dates
        dates.append(current)
        n += 1


def next_occurrence(start, frequency, after, end=None):
    """Primera fecha de cuota posterior a `after`, o None si la recurrencia ya terminó."""
    step = FREQUENCIES[frequency][1]
    n = 0
    while True:
        current = add_months(start, step * n)
        if end and current > end:
            return None
        if current > after:
            return current
        n += 1


def pending_occurrences(plan, received_dates, today):
    """Cuotas vencidas sin donación registrada. Solo las recurrencias activas generan pendientes."""
    if plan["status"] != "activa":
        return []
    start = date.fromisoformat(plan["start_date"])
    end = date.fromisoformat(plan["end_date"]) if plan["end_date"] else None
    received = set(received_dates)
    return [d for d in occurrence_dates(start, plan["frequency"], today, end) if d.isoformat() not in received]


def transition(current_status, action):
    """Devuelve el nuevo estado o lanza ValueError si la acción no está permitida."""
    if action not in TRANSITIONS:
        raise ValueError("Acción desconocida.")
    allowed, new_status = TRANSITIONS[action]
    if current_status not in allowed:
        raise ValueError(f"No se puede {action} una recurrencia {STATUSES.get(current_status, current_status).lower()}.")
    return new_status
