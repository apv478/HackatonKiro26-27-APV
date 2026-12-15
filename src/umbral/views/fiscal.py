"""Herramientas fiscales: simulador orientativo de deducciones (R10)."""

from datetime import date

from flask import Blueprint, render_template, request

from .. import repository
from ..tax_rules import REGIMES, SUPPORTED_YEARS, UnsupportedYear, is_recurrent, simulate
from ..validators import ValidationError, parse_amount

bp = Blueprint("fiscal", __name__, url_prefix="/fiscal")

LABELS = {"regime": "Tipo de donante", "year": "Ejercicio fiscal", "amount": "Importe donado",
          "limit_base": "Base liquidable o imponible"}


@bp.route("/simulador", methods=["GET", "POST"])
def simulator():
    """GET muestra el formulario (opcionalmente precargado desde un donante); POST calcula. No guarda nada."""
    default_year = date.today().year if date.today().year in SUPPORTED_YEARS else SUPPORTED_YEARS[-1]
    values = {"regime": "irpf", "year": str(default_year), "amount": "", "recurrent": "", "limit_base": ""}
    prefill = None
    donor_id = request.args.get("donante", type=int)
    if request.method == "GET" and donor_id:
        prefill = _prefill_from_donor(donor_id, request.args.get("anio", type=int) or default_year)
        if prefill:
            values.update(prefill["values"])

    result, errors = None, {}
    if request.method == "POST":
        values = {key: request.form.get(key, "") for key in values}
        result, errors = _calculate(values)

    return render_template("fiscal/simulator.html", values=values, errors=errors, labels=LABELS, result=result,
                           regimes=REGIMES, years=SUPPORTED_YEARS, donors=repository.donor_options(),
                           prefill=prefill), (422 if errors else 200)


def _calculate(values):
    errors = {}
    regime = values["regime"] if values["regime"] in REGIMES else None
    if not regime:
        errors["regime"] = "Elige el tipo de donante."
    try:
        year = int(values["year"])
    except ValueError:
        year = None
        errors["year"] = "Elige el ejercicio."
    try:
        amount = parse_amount(values["amount"])
    except ValidationError as exc:
        amount, errors["amount"] = None, str(exc)
    limit_base = None
    if values["limit_base"].strip():
        try:
            limit_base = parse_amount(values["limit_base"])
        except ValidationError as exc:
            errors["limit_base"] = str(exc)
    if errors:
        return None, errors
    try:
        return simulate(regime, year, amount, recurrent=values["recurrent"] == "1", limit_base_cents=limit_base), {}
    except UnsupportedYear as exc:
        return None, {"year": str(exc)}


def _prefill_from_donor(donor_id, year):
    donor = repository.get_donor(donor_id)
    if not donor:
        return None
    totals = repository.donor_totals_by_year(donor_id)
    recurrent = is_recurrent(totals, year)
    return {
        "donor": donor, "year": year, "totals": {y: totals.get(y, 0) for y in (year - 2, year - 1, year)},
        "values": {"regime": "irpf" if donor["kind"] == "fisica" else "is", "year": str(year),
                   "amount": f"{totals.get(year, 0) // 100},{totals.get(year, 0) % 100:02d}" if totals.get(year) else "",
                   "recurrent": "1" if recurrent else ""},
        "recurrent": recurrent,
    }
