from pathlib import Path

from umbral import seed

DATA = Path(__file__).resolve().parents[1] / "data" / seed.DATA_FILE


def test_empty_dashboard_shows_start(client):
    html = client.get("/").get_data(as_text=True)
    assert "Empieza aquí" in html
    assert "0,00 €" in html


def test_seed_is_valid_and_reproducible(app):
    with app.app_context():
        first = seed.load(DATA)
        second = seed.load(DATA)
    assert first == second == {"donors": 12, "donations": 18, "certificates": 5, "recurring": 2}


def test_dashboard_figures_come_from_database(app, client):
    with app.app_context():
        seed.load(DATA)
        from umbral.db import get_db
        total = get_db().execute("SELECT SUM(amount_cents) FROM donations").fetchone()[0]
    from umbral.money import format_eur
    html = client.get("/").get_data(as_text=True)
    assert format_eur(total) in html
    assert "Empieza aquí" not in html
    assert "Talleres Cierzo, S.L." in html  # donación reciente
    assert "Ver los datos del gráfico" in html
