from datetime import date, timedelta

import pytest
from test_donations import donor_id
from test_donors import csrf

from umbral.recurring import add_months, next_occurrence, occurrence_dates, pending_occurrences, transition


# ---------- Reglas puras ----------

def test_add_months_clamps_to_month_end():
    assert add_months(date(2026, 1, 31), 1) == date(2026, 2, 28)
    assert add_months(date(2028, 1, 31), 1) == date(2028, 2, 29)
    assert add_months(date(2026, 1, 31), 2) == date(2026, 3, 31)  # vuelve al día 31
    assert add_months(date(2026, 11, 15), 3) == date(2027, 2, 15)


@pytest.mark.parametrize("frequency,expected", [
    ("mensual", 12), ("trimestral", 4), ("semestral", 2), ("anual", 1),
])
def test_occurrences_per_frequency(frequency, expected):
    assert len(occurrence_dates(date(2026, 1, 1), frequency, until=date(2026, 12, 31))) == expected


def test_occurrences_respect_end_date_and_future_start():
    dates = occurrence_dates(date(2026, 1, 10), "mensual", until=date(2026, 12, 31), end=date(2026, 3, 15))
    assert dates == [date(2026, 1, 10), date(2026, 2, 10), date(2026, 3, 10)]
    assert occurrence_dates(date(2027, 1, 1), "mensual", until=date(2026, 12, 31)) == []


def test_next_occurrence():
    assert next_occurrence(date(2026, 1, 5), "trimestral", after=date(2026, 5, 1)) == date(2026, 7, 5)
    assert next_occurrence(date(2026, 1, 5), "mensual", after=date(2026, 5, 1), end=date(2026, 4, 30)) is None


def test_pending_skips_received_and_inactive_plans():
    plan = {"status": "activa", "start_date": "2026-01-01", "end_date": None, "frequency": "mensual"}
    pending = pending_occurrences(plan, ["2026-01-01", "2026-02-01"], today=date(2026, 4, 15))
    assert pending == [date(2026, 3, 1), date(2026, 4, 1)]
    assert pending_occurrences({**plan, "status": "pausada"}, [], date(2026, 4, 15)) == []
    assert pending_occurrences({**plan, "status": "cancelada"}, [], date(2026, 4, 15)) == []


def test_transitions():
    assert transition("activa", "pausar") == "pausada"
    assert transition("pausada", "reactivar") == "activa"
    assert transition("pausada", "cancelar") == "cancelada"
    for status, action in (("cancelada", "reactivar"), ("cancelada", "pausar"), ("activa", "reactivar"), ("activa", "borrar")):
        with pytest.raises(ValueError):
            transition(status, action)


# ---------- Integración ----------

def create_plan(client, did, **overrides):
    start = (date.today() - timedelta(days=65)).replace(day=1).isoformat()
    data = {"donor_id": did, "amount": "20", "frequency": "mensual", "start_date": start, "end_date": "",
            "payment_method": "domiciliacion", "purpose": "Mentoría y orientación laboral",
            **overrides, "csrf_token": csrf(client, "/donaciones-periodicas/nueva")}
    return client.post("/donaciones-periodicas/nueva", data=data)


def plan_id(response):
    return response.headers["Location"].rstrip("/").split("/")[-1]


def donation_count(app):
    with app.app_context():
        from umbral.db import get_db
        return get_db().execute("SELECT COUNT(*) FROM donations").fetchone()[0]


def confirm(client, pid, occurrence, received=None):
    token = csrf(client, "/entidad")
    return client.post(f"/donaciones-periodicas/{pid}/cuotas",
                       data={"occurrence": occurrence, "received_date": received or occurrence, "csrf_token": token})


def test_creating_a_plan_does_not_register_donations(client, app):
    pid = plan_id(create_plan(client, donor_id(client)))
    assert donation_count(app) == 0
    html = client.get(f"/donaciones-periodicas/{pid}").get_data(as_text=True)
    assert "Cuotas pendientes de confirmar" in html and "Confirmar recibida" in html


def test_confirming_an_occurrence_creates_one_donation_and_no_duplicates(client, app):
    pid = plan_id(create_plan(client, donor_id(client)))
    first = (date.today() - timedelta(days=65)).replace(day=1).isoformat()
    assert confirm(client, pid, first).status_code == 302
    confirm(client, pid, first)  # segunda vez: no duplica
    assert donation_count(app) == 1
    with app.app_context():
        from umbral.db import get_db
        row = get_db().execute("SELECT amount_cents, recurring_id, occurrence_date FROM donations").fetchone()
        assert (row["amount_cents"], row["recurring_id"], row["occurrence_date"]) == (2000, int(pid), first)


def test_cannot_confirm_future_or_unknown_occurrences(client, app):
    pid = plan_id(create_plan(client, donor_id(client)))
    future = (date.today() + timedelta(days=40)).isoformat()
    confirm(client, pid, future)
    confirm(client, pid, "2001-01-01")
    assert donation_count(app) == 0


def test_received_date_cannot_be_future(client, app):
    pid = plan_id(create_plan(client, donor_id(client)))
    first = (date.today() - timedelta(days=65)).replace(day=1).isoformat()
    confirm(client, pid, first, received=(date.today() + timedelta(days=1)).isoformat())
    assert donation_count(app) == 0


def test_pause_reactivate_cancel(client, app):
    pid = plan_id(create_plan(client, donor_id(client)))
    first = (date.today() - timedelta(days=65)).replace(day=1).isoformat()

    def act(action):
        return client.post(f"/donaciones-periodicas/{pid}/estado",
                           data={"action": action, "csrf_token": csrf(client, "/entidad")}, follow_redirects=True)

    assert "Pausada" in act("pausar").get_data(as_text=True)
    confirm(client, pid, first)
    assert donation_count(app) == 0  # pausada: no se confirman cuotas
    act("reactivar")
    confirm(client, pid, first)
    assert donation_count(app) == 1
    html = act("cancelar").get_data(as_text=True)
    assert "Cancelada" in html
    assert "No se puede reactivar" in act("reactivar").get_data(as_text=True)
    assert donation_count(app) == 1  # cancelar conserva lo recibido


def test_plan_validation(client):
    did = donor_id(client)
    response = create_plan(client, did, amount="0", frequency="diaria", start_date="2026-05-10", end_date="2026-05-01")
    html = response.get_data(as_text=True)
    assert response.status_code == 422
    assert "mayor que 0" in html
    assert "Elige la periodicidad" in html
    assert "anterior a la de inicio" in html


def test_recurring_routes_require_csrf(client):
    pid = plan_id(create_plan(client, donor_id(client)))
    assert client.post(f"/donaciones-periodicas/{pid}/estado", data={"action": "cancelar"}).status_code == 400
    assert client.post(f"/donaciones-periodicas/{pid}/cuotas", data={}).status_code == 400
    assert client.get("/donaciones-periodicas/999").status_code == 404


def test_listing_shows_plans(client):
    create_plan(client, donor_id(client))
    html = client.get("/donaciones-periodicas").get_data(as_text=True)
    assert "Marta Ruiz Peña" in html and "20,00 €" in html and "Mensual" in html


def test_existing_database_is_migrated(tmp_path):
    import sqlite3

    from umbral import create_app

    path = tmp_path / "old.db"
    old = sqlite3.connect(path)
    old.executescript("""
        CREATE TABLE donors (id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, name TEXT NOT NULL,
            nif TEXT NOT NULL UNIQUE, address TEXT NOT NULL, postal_code TEXT NOT NULL, city TEXT NOT NULL,
            province TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT (datetime('now')),
            updated_at TEXT NOT NULL DEFAULT (datetime('now')));
        CREATE TABLE donations (id INTEGER PRIMARY KEY AUTOINCREMENT, donor_id INTEGER NOT NULL REFERENCES donors(id),
            date TEXT NOT NULL, amount_cents INTEGER NOT NULL, payment_method TEXT NOT NULL, purpose TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now')));
    """)
    old.close()
    create_app({"TESTING": True, "DATABASE": str(path), "SECRET_KEY": "test"})
    columns = {row[1] for row in sqlite3.connect(path).execute("PRAGMA table_info(donations)")}
    assert {"recurring_id", "occurrence_date"} <= columns
