"""Donantes: alta, edición, ficha y búsqueda (R2)."""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from .. import repository
from ..validators import DONOR_KINDS, donor_form

bp = Blueprint("donors", __name__, url_prefix="/donantes")

LABELS = {
    "kind": "Tipo de donante", "name": "Nombre y apellidos o razón social", "nif": "NIF",
    "address": "Dirección", "postal_code": "Código postal", "city": "Municipio",
    "province": "Provincia", "consent": "Información y consentimiento",
}


@bp.get("")
def index():
    query = request.args.get("q", "")[:80]
    return render_template("donors/index.html", donors=repository.list_donors(query), query=query)


@bp.route("/nuevo", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        form = donor_form(request.form)
        if request.form.get("consent") != "1":
            form.errors["consent"] = "Marca la casilla para confirmar que la persona donante ha recibido la información y consiente el tratamiento."
        if form.ok and repository.find_donor_by_nif(form.data["nif"]):
            form.errors["nif"] = "Ya hay un donante registrado con este NIF."
        if form.ok:
            donor_id = repository.create_donor(form.data)
            flash(f"Donante «{form.data['name']}» dado de alta.", "success")
            return redirect(url_for("donors.detail", donor_id=donor_id))
        return _render_form(request.form, form.errors, is_new=True), 422
    return _render_form({"kind": "fisica"}, {}, is_new=True)


@bp.route("/<int:donor_id>/editar", methods=["GET", "POST"])
def edit(donor_id):
    donor = repository.get_donor(donor_id) or abort(404)
    if request.method == "POST":
        form = donor_form(request.form)
        if form.ok:
            other = repository.find_donor_by_nif(form.data["nif"])
            if other and other["id"] != donor_id:
                form.errors["nif"] = "Ya hay otro donante registrado con este NIF."
        if form.ok:
            repository.update_donor(donor_id, form.data)
            flash("Datos del donante actualizados.", "success")
            return redirect(url_for("donors.detail", donor_id=donor_id))
        return _render_form(request.form, form.errors, is_new=False, donor=donor), 422
    return _render_form(dict(donor), {}, is_new=False, donor=donor)


@bp.get("/<int:donor_id>")
def detail(donor_id):
    donor = repository.get_donor(donor_id) or abort(404)
    donations = repository.list_donations(donor_id=donor_id)
    return render_template("donors/detail.html", donor=donor, donations=donations, kinds=DONOR_KINDS,
                           total_cents=sum(d["amount_cents"] for d in donations),
                           years=sorted({d["date"][:4] for d in donations}, reverse=True))


def _render_form(values, errors, *, is_new, donor=None):
    return render_template("donors/form.html", values=values, errors=errors, labels=LABELS,
                           is_new=is_new, donor=donor, kinds=DONOR_KINDS)
