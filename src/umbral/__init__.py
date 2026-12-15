"""Fundación Umbral · gestión de donaciones y certificados fiscales (demo)."""

import os
import secrets
from datetime import date
from pathlib import Path

from flask import Flask, render_template, request

PROJECT_ROOT = Path(__file__).resolve().parents[2]

NAV_ITEMS = [
    ("dashboard.index", "Panel", "dashboard"),
    ("donors.index", "Donantes", "donors"),
    ("donations.index", "Donaciones", "donations"),
    ("entity.edit", "Entidad", "entity"),
]

MONTHS_ES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
             "agosto", "septiembre", "octubre", "noviembre", "diciembre")


def create_app(test_config=None):
    app = Flask(__name__, instance_path=str(PROJECT_ROOT / "instance"))
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("UMBRAL_SECRET_KEY") or secrets.token_hex(32),
        DATABASE=os.path.join(app.instance_path, "umbral.db"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=64 * 1024,
    )
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)

    from . import db, security

    db.init_app(app)
    security.init_app(app)
    _register_filters(app)

    from .views import certificates, dashboard, donations, donors, entity, pages

    for module in (pages, dashboard, entity, donors, donations, certificates):
        app.register_blueprint(module.bp)

    @app.context_processor
    def inject_nav():
        items = [
            {"endpoint": ep, "label": label, "active": request.blueprint == bp}
            for ep, label, bp in NAV_ITEMS
            if ep in app.view_functions
        ]
        return {"nav_items": items, "nav_endpoints": set(app.view_functions)}

    @app.errorhandler(400)
    @app.errorhandler(404)
    def http_error(error):
        return render_template("error.html", error=error), error.code

    return app


def _register_filters(app):
    from .money import format_eur
    from .validators import PAYMENT_METHODS, mask_nif

    def date_es(value):
        if not value:
            return ""
        d = value if isinstance(value, date) else date.fromisoformat(str(value)[:10])
        return f"{d.day} de {MONTHS_ES[d.month - 1]} de {d.year}"

    app.jinja_env.filters.update(
        eur=format_eur,
        mask_nif=mask_nif,
        date_es=date_es,
        payment_label=lambda key: PAYMENT_METHODS.get(key, key),
    )
