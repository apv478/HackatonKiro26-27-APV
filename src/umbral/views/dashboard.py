"""Panel de inicio (R5): todos los indicadores se calculan desde la base de datos."""

from datetime import date

from flask import Blueprint, render_template

from .. import repository
from ..certificates import missing_requirements

bp = Blueprint("dashboard", __name__)

MONTH_ABBR = ("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic")


@bp.get("/")
def index():
    year = date.today().year
    stats = repository.dashboard_stats(year)
    months = repository.totals_by_month(year)
    peak = max(months) or 1
    purposes = repository.totals_by_purpose(year)
    purpose_peak = max((p["total"] for p in purposes), default=0) or 1
    return render_template(
        "dashboard.html",
        stats=stats,
        recent=repository.list_donations(limit=6),
        months=[{"label": MONTH_ABBR[i], "cents": c, "pct": round(c * 100 / peak)} for i, c in enumerate(months)],
        purposes=[{"purpose": p["purpose"], "n": p["n"], "cents": p["total"],
                   "pct": round(p["total"] * 100 / purpose_peak)} for p in purposes],
        entity=repository.get_entity(),
        entity_issues=missing_requirements(repository.get_entity()),
    )
