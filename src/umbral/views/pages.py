"""Páginas estáticas: textos legales y declaración de accesibilidad (R7.1)."""

from flask import Blueprint, render_template

bp = Blueprint("pages", __name__)


@bp.get("/aviso-legal")
def legal():
    return render_template("pages/aviso_legal.html")


@bp.get("/privacidad")
def privacy():
    return render_template("pages/privacidad.html")


@bp.get("/accesibilidad")
def accessibility():
    return render_template("pages/accesibilidad.html")
