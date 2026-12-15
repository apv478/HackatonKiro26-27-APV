"""Ficha de la entidad (R1)."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from .. import repository
from ..validators import entity_form

bp = Blueprint("entity", __name__, url_prefix="/entidad")

LABELS = {
    "name": "Denominación", "nif": "NIF de la entidad", "address": "Dirección",
    "postal_code": "Código postal", "city": "Municipio", "province": "Provincia",
    "signer_name": "Nombre de quien firma", "signer_role": "Cargo de quien firma",
}


@bp.route("", methods=["GET", "POST"])
def edit():
    if request.method == "POST":
        form = entity_form(request.form)
        if form.ok:
            repository.save_entity(form.data)
            flash("Ficha de la entidad guardada.", "success")
            return redirect(url_for("entity.edit"))
        return render_template("entity.html", values=request.form, errors=form.errors, labels=LABELS), 422
    entity = repository.get_entity()
    return render_template("entity.html", values=dict(entity), errors={}, labels=LABELS)
