from datetime import date, timedelta

from test_donors import DONOR, create_donor, csrf

from umbral.money import cents_to_input, format_eur


def test_format_eur():
    assert format_eur(0) == "0,00 €"
    assert format_eur(5) == "0,05 €"
    assert format_eur(123456789) == "1.234.567,89 €"
    assert cents_to_input(125075) == "1250,75"


def donor_id(client):
    return create_donor(client).headers["Location"].rstrip("/").split("/")[-1]


def post_donation(client, did, **overrides):
    data = {"donor_id": did, "date": "2026-03-10", "amount": "1.250,75",
            "payment_method": "transferencia", "purpose": "Mentoría y orientación laboral",
            **overrides, "csrf_token": csrf(client, "/donaciones/nueva")}
    return client.post("/donaciones/nueva", data=data)


def test_register_donation_stores_cents_and_shows_history(client, app):
    did = donor_id(client)
    response = post_donation(client, did)
    assert response.status_code == 302
    with app.app_context():
        from umbral.db import get_db
        row = get_db().execute("SELECT amount_cents, date FROM donations").fetchone()
        assert row["amount_cents"] == 125075 and row["date"] == "2026-03-10"
    history = client.get(f"/donantes/{did}").get_data(as_text=True)
    assert "1.250,75 €" in history and "Mentoría y orientación laboral" in history
    listing = client.get("/donaciones?anio=2026").get_data(as_text=True)
    assert "1 donación" in listing
    assert "0 donaciones" in client.get("/donaciones?anio=2020").get_data(as_text=True)


def test_donation_validation_errors(client):
    did = donor_id(client)
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    response = post_donation(client, did, amount="-3", date=tomorrow, payment_method="cheque", purpose="")
    html = response.get_data(as_text=True)
    assert response.status_code == 422
    assert "mayor que 0" in html
    assert "posterior a hoy" in html
    assert "Elige la forma de pago" in html
    assert "Escribe el destino" in html


def test_donation_unknown_donor(client):
    donor_id(client)
    response = post_donation(client, "999")
    assert response.status_code == 422


def test_new_donation_without_donors_explains(client):
    html = client.get("/donaciones/nueva").get_data(as_text=True)
    assert "dar de alta a la persona o entidad donante" in html
