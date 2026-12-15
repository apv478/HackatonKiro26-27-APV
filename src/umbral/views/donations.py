"""Donaciones: registro e histórico (R3)."""

from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from .. import repository
from ..money import format_eur
from ..validators import PAYMENT_METHODS, donation_form, mask_nif

bp = Blueprint("donations", __name__, url_prefix="/donaciones")

LABELS = {
    "donor_id": "Donante", "date": "Fecha de la donación", "amount": "Importe",
    "payment_method": "Forma de pago", "purpose": "Destino de la donación",
}

PURPOSE_SUGGESTIONS = (
    "Programa de formación profesional para jóvenes",
    "Mentoría y orientación laboral",
    "Becas de transporte y material formativo",
    "Fines generales de la fundación",
)


@bp.get("")
def index():
    donor_id = request.args.get("donante", type=int)
    year = request.args.get("anio", type=int)
    donations = repository.list_donations(donor_id=donor_id, year=year)
    return render_template(
        "donations/index.html",
        donations=donations,
        total=sum(d["amount_cents"] for d in donations),
        donors=repository.donor_options(),
        years=repository.donation_years(),
        selected_donor=donor_id,
        selected_year=year,
    )


@bp.route("/nueva", methods=["GET", "POST"])
def create():
    donors = repository.donor_options()
    if request.method == "POST":
        form = donation_form(request.form)
        if form.ok and not repository.get_donor(form.data["donor_id"]):
            form.errors["donor_id"] = "Elige un donante de la lista."
        if form.ok:
            donation_id = repository.create_donation(form.data)
            flash(f"Donación de {format_eur(form.data['amount_cents'])} registrada.", "success")
            return redirect(url_for("donations.created", donation_id=donation_id))
        return _render_form(request.form, form.errors, donors), 422
    values = {"donor_id": request.args.get("donante", ""), "date": date.today().isoformat()}
    return _render_form(values, {}, donors)


@bp.get("/<int:donation_id>")
def created(donation_id):
    donation = repository.get_donation(donation_id) or abort(404)
    return render_template("donations/detail.html", donation=donation)


def _render_form(values, errors, donors):
    return render_template(
        "donations/form.html", values=values, errors=errors, labels=LABELS, donors=donors,
        donors_options=[(d["id"], f"{d['name']} · {mask_nif(d['nif'])}") for d in donors],
        payment_methods=PAYMENT_METHODS, purposes=PURPOSE_SUGGESTIONS, today=date.today().isoformat(),
    )
