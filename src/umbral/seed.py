"""Carga de datos sintéticos reproducibles (R7.4). Borra los datos actuales."""

import json
from datetime import date

from . import repository
from .db import get_db, init_db
from .recurring import FREQUENCIES
from .validators import donation_form, donor_form, entity_form, recurring_form

DATA_FILE = "datos_sinteticos.json"


def load(path):
    """Valida cada registro con los mismos validadores que la interfaz y lo inserta."""
    data = json.loads(path.read_text(encoding="utf-8"))
    db = get_db()
    db.executescript("DROP TABLE IF EXISTS annual_certificates; DROP TABLE IF EXISTS certificates; "
                     "DROP TABLE IF EXISTS donations; DROP TABLE IF EXISTS recurring_donations; "
                     "DROP TABLE IF EXISTS donors; DROP TABLE IF EXISTS entity;")
    init_db(db)

    entity = entity_form({k: str(v) for k, v in data["entity"].items()})
    _check(entity, "entidad")
    repository.save_entity(entity.data)

    ids = {}
    for raw in data["donors"]:
        form = donor_form(raw)
        _check(form, raw["name"])
        ids[raw["key"]] = repository.create_donor(form.data)

    donation_ids = []
    for raw in data["donations"]:
        form = donation_form({**raw, "donor_id": str(ids[raw["donor"]])})
        _check(form, f"donación {raw}")
        donation_ids.append(repository.create_donation(form.data))

    for raw in data.get("recurring", []):
        form = recurring_form({**raw, "donor_id": str(ids[raw["donor"]])}, FREQUENCIES)
        _check(form, f"donación periódica {raw}")
        repository.create_recurring(form.data)

    for index in data.get("certificates_for", []):
        donation = repository.get_donation(donation_ids[index])
        repository.issue_certificate(donation["id"], donation["date"], date.fromisoformat(donation["date"]))

    return {"donors": len(ids), "donations": len(donation_ids), "certificates": len(data.get("certificates_for", [])),
            "recurring": len(data.get("recurring", []))}


def _check(form, label):
    if not form.ok:
        raise ValueError(f"Dato sintético no válido ({label}): {form.errors}")
