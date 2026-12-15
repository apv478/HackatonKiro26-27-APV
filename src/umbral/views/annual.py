"""Certificados anuales por donante y ejercicio (R8)."""

from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from .. import repository
from ..certificates import build_annual_certificate, missing_requirements

bp = Blueprint("annual", __name__, url_prefix="/certificados-anuales")


@bp.get("")
def index():
    years = repository.donation_years()
    year = request.args.get("anio", type=int)
    donor_id = request.args.get("donante", type=int)
    if year and donor_id:
        return redirect(url_for("annual.show", donor_id=donor_id, year=year))
    return render_template("annual/index.html", years=years, donors=repository.donor_options(),
                           issued=repository.list_annual_certificates(),
                           default_year=int(years[0]) if years else date.today().year)


@bp.get("/<int:donor_id>/<int:year>")
def show(donor_id, year):
    donor = repository.get_donor(donor_id) or abort(404)
    entity = repository.get_entity()
    donations = repository.donations_for_year(donor_id, year)
    certificate = repository.get_annual_certificate(donor_id, year)
    document, outdated = None, False
    if certificate and donations and not missing_requirements(entity):
        document = build_annual_certificate(entity, donor, donations, certificate, year)
        outdated = (document["total_cents"] != certificate["total_cents"]
                    or document["count"] != certificate["donation_count"])
    return render_template("annual/show.html", donor=donor, year=year, donations=donations,
                           total_cents=sum(d["amount_cents"] for d in donations),
                           reasons=missing_requirements(entity), certificate=certificate,
                           doc=document, outdated=outdated)


@bp.post("/<int:donor_id>/<int:year>")
def issue(donor_id, year):
    repository.get_donor(donor_id) or abort(404)
    if missing_requirements(repository.get_entity()):
        flash("No se puede emitir el certificado: revisa la ficha de la entidad.", "error")
        return redirect(url_for("annual.show", donor_id=donor_id, year=year))
    donations = repository.donations_for_year(donor_id, year)
    if not donations:
        flash(f"No hay donaciones en {year}: no se puede emitir el certificado anual.", "error")
        return redirect(url_for("annual.show", donor_id=donor_id, year=year))
    certificate = repository.issue_annual_certificate(
        donor_id, year, sum(d["amount_cents"] for d in donations), len(donations), date.today())
    flash(f"Certificado anual {certificate['number']} emitido.", "success")
    return redirect(url_for("annual.show", donor_id=donor_id, year=year))
