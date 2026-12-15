"""Donaciones periódicas: planes programados y confirmación de cuotas recibidas (R9)."""

from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from .. import repository
from ..money import format_eur
from ..recurring import FREQUENCIES, STATUSES, next_occurrence, pending_occurrences, transition
from ..validators import PAYMENT_METHODS, ValidationError, mask_nif, parse_date, recurring_form

bp = Blueprint("recurring", __name__, url_prefix="/donaciones-periodicas")

LABELS = {
    "donor_id": "Donante", "amount": "Importe de cada cuota", "frequency": "Periodicidad",
    "start_date": "Fecha de inicio", "end_date": "Fecha de finalización",
    "payment_method": "Forma de pago prevista", "purpose": "Destino de la donación",
}
FREQUENCY_LABELS = {key: label for key, (label, _months) in FREQUENCIES.items()}


@bp.get("")
def index():
    today = date.today()
    plans = []
    for plan in repository.list_recurring():
        pending = pending_occurrences(plan, repository.received_occurrences(plan["id"]), today)
        upcoming = None
        if plan["status"] == "activa":
            upcoming = next_occurrence(date.fromisoformat(plan["start_date"]), plan["frequency"], today,
                                       date.fromisoformat(plan["end_date"]) if plan["end_date"] else None)
        plans.append({"plan": plan, "pending": len(pending), "upcoming": upcoming})
    return render_template("recurring/index.html", plans=plans, frequencies=FREQUENCY_LABELS, statuses=STATUSES)


@bp.route("/nueva", methods=["GET", "POST"])
def create():
    donors = repository.donor_options()
    if request.method == "POST":
        form = recurring_form(request.form, FREQUENCIES)
        if form.ok and not repository.get_donor(form.data["donor_id"]):
            form.errors["donor_id"] = "Elige un donante de la lista."
        if form.ok:
            plan_id = repository.create_recurring(form.data)
            flash(f"Donación periódica de {format_eur(form.data['amount_cents'])} programada. "
                  "Las cuotas se registran cuando confirmes que se han recibido.", "success")
            return redirect(url_for("recurring.detail", recurring_id=plan_id))
        return _render_form(request.form, form.errors, donors), 422
    return _render_form({"donor_id": request.args.get("donante", ""), "start_date": date.today().isoformat(),
                         "frequency": "mensual"}, {}, donors)


@bp.get("/<int:recurring_id>")
def detail(recurring_id):
    plan = repository.get_recurring(recurring_id) or abort(404)
    received = repository.received_occurrences(recurring_id)
    return render_template(
        "recurring/detail.html", plan=plan, frequencies=FREQUENCY_LABELS, statuses=STATUSES,
        pending=pending_occurrences(plan, received, date.today()),
        donations=[d for d in repository.list_donations(donor_id=plan["donor_id"]) if d["recurring_id"] == recurring_id],
        today=date.today().isoformat(),
    )


@bp.post("/<int:recurring_id>/estado")
def change_status(recurring_id):
    plan = repository.get_recurring(recurring_id) or abort(404)
    try:
        new_status = transition(plan["status"], request.form.get("action", ""))
    except ValueError as exc:
        flash(str(exc), "error")
    else:
        repository.set_recurring_status(recurring_id, new_status)
        flash(f"Donación periódica {STATUSES[new_status].lower()}.", "success")
    return redirect(url_for("recurring.detail", recurring_id=recurring_id))


@bp.post("/<int:recurring_id>/cuotas")
def confirm_occurrence(recurring_id):
    plan = repository.get_recurring(recurring_id) or abort(404)
    pending = {d.isoformat(): d for d in pending_occurrences(plan, repository.received_occurrences(recurring_id), date.today())}
    occurrence = pending.get(request.form.get("occurrence", ""))
    if occurrence is None:
        flash("Esa cuota no está pendiente: ya se registró, no ha vencido o la recurrencia no está activa.", "error")
        return redirect(url_for("recurring.detail", recurring_id=recurring_id))
    try:
        received_on = parse_date(request.form.get("received_date"))
    except ValidationError as exc:
        flash(f"Fecha de recepción: {exc}", "error")
        return redirect(url_for("recurring.detail", recurring_id=recurring_id))
    if repository.register_occurrence(plan, occurrence, received_on) is None:
        flash("Esa cuota ya estaba registrada.", "error")
    else:
        flash(f"Cuota del {occurrence.strftime('%d/%m/%Y')} registrada como donación recibida.", "success")
    return redirect(url_for("recurring.detail", recurring_id=recurring_id))


def _render_form(values, errors, donors):
    return render_template(
        "recurring/form.html", values=values, errors=errors, labels=LABELS, donors=donors,
        donors_options=[(d["id"], f"{d['name']} · {mask_nif(d['nif'])}") for d in donors],
        frequencies=FREQUENCY_LABELS, payment_methods=PAYMENT_METHODS,
    )
