"""Fundación Umbral · gestión de donaciones y certificados fiscales (demo)."""

import os
import secrets
from pathlib import Path

from flask import Flask, render_template, request

PROJECT_ROOT = Path(__file__).resolve().parents[2]

NAV_ITEMS = [
    ("dashboard.index", "Panel", "dashboard"),
    ("donors.index", "Donantes", "donors"),
    ("donations.index", "Donaciones", "donations"),
    ("recurring.index", "Periódicas", "recurring"),
    ("annual.index", "Certificados", "annual"),
    ("fiscal.simulator", "Fiscal", "fiscal"),
    ("entity.edit", "Entidad", "entity"),
]


def create_app(test_config=None):
    app = Flask(__name__, instance_path=str(PROJECT_ROOT / "instance"))
    app.config.from_mapping(
        # Sin clave fija en el repositorio: si no hay variable de entorno, una aleatoria por arranque.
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

    from .views import annual, certificates, dashboard, donations, donors, entity, fiscal, pages, recurring

    for module in (pages, dashboard, entity, donors, donations, certificates, annual, recurring, fiscal):
        app.register_blueprint(module.bp)

    @app.context_processor
    def inject_nav():
        items = [
            {"endpoint": ep, "label": label, "active": request.blueprint == bp}
            for ep, label, bp in NAV_ITEMS
        ]
        return {"nav_items": items}

    @app.errorhandler(400)
    @app.errorhandler(404)
    def http_error(error):
        return render_template("error.html", error=error), error.code

    return app


def _register_filters(app):
    from .dates import long_date
    from .money import format_eur
    from .validators import PAYMENT_METHODS, mask_nif

    app.jinja_env.filters.update(
        eur=format_eur,
        mask_nif=mask_nif,
        date_es=long_date,
        payment_label=lambda key: PAYMENT_METHODS.get(key, key),
    )
