"""Fundación Umbral · gestión de donaciones y certificados fiscales (demo)."""

import os
import secrets
from pathlib import Path

from flask import Flask, request

PROJECT_ROOT = Path(__file__).resolve().parents[2]

NAV_ITEMS = [
    ("dashboard.index", "Panel", "dashboard"),
    ("donors.index", "Donantes", "donors"),
    ("donations.index", "Donaciones", "donations"),
    ("entity.edit", "Entidad", "entity"),
]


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

    from .views import dashboard, pages

    for module in (pages, dashboard):
        app.register_blueprint(module.bp)

    @app.context_processor
    def inject_nav():
        items = [
            {"endpoint": ep, "label": label, "active": request.blueprint == bp}
            for ep, label, bp in NAV_ITEMS
            if ep in app.view_functions
        ]
        return {"nav_items": items}

    return app
