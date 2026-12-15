"""Certificado individual imprimible (R4)."""

from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, url_for

from .. import repository
from ..certificates import build_certificate, missing_requirements

bp = Blueprint("certificates", __name__, url_prefix="/donaciones")


@bp.get("/<int:donation_id>/certificado")
def show(donation_id):
    donation = repository.get_donation(donation_id) or abort(404)
    entity = repository.get_entity()
    reasons = missing_requirements(entity)
    certificate = repository.get_certificate(donation_id)
    document = None
    if certificate and not reasons:
        donor = repository.get_donor(donation["donor_id"])
        document = build_certificate(entity, donor, donation, certificate)
    return render_template("certificates/show.html", donation=donation, reasons=reasons,
                           certificate=certificate, doc=document)


@bp.post("/<int:donation_id>/certificado")
def issue(donation_id):
    donation = repository.get_donation(donation_id) or abort(404)
    if missing_requirements(repository.get_entity()):
        flash("No se puede emitir el certificado: revisa la ficha de la entidad.", "error")
        return redirect(url_for("certificates.show", donation_id=donation_id))
    certificate = repository.issue_certificate(donation_id, donation["date"], date.today())
    flash(f"Certificado {certificate['number']} emitido.", "success")
    return redirect(url_for("certificates.show", donation_id=donation_id))
