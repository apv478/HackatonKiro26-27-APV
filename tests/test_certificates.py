import pytest
from test_donations import donor_id, post_donation
from test_donors import csrf

from umbral.certificates import amount_in_words, missing_requirements, number_to_words


@pytest.mark.parametrize("n,words", [
    (0, "cero"), (1, "uno"), (16, "dieciséis"), (21, "veintiuno"), (45, "cuarenta y cinco"),
    (100, "cien"), (101, "ciento uno"), (550, "quinientos cincuenta"), (1000, "mil"),
    (1250, "mil doscientos cincuenta"), (21000, "veintiún mil"), (999999, "novecientos noventa y nueve mil novecientos noventa y nueve"),
])
def test_number_to_words(n, words):
    assert number_to_words(n) == words


def test_amount_in_words():
    assert amount_in_words(125075) == "mil doscientos cincuenta euros con setenta y cinco céntimos"
    assert amount_in_words(100) == "un euro"
    assert amount_in_words(2101) == "veintiún euros con un céntimo"
    assert amount_in_words(100_000_000) == "un millón de euros"


def test_missing_requirements():
    entity = {"law_49_2002": 0, "beneficiary_art16": 1, "nif": "G99123457", "signer_name": "A", "signer_role": "B"}
    assert len(missing_requirements(entity)) == 1


def issue(client, donation_id):
    token = csrf(client, "/entidad")  # el token es de sesión, sirve para cualquier formulario
    return client.post(f"/donaciones/{donation_id}/certificado", data={"csrf_token": token})


def make_donation(client, **kw):
    did = donor_id(client)
    location = post_donation(client, did, **kw).headers["Location"]
    return location.rstrip("/").split("/")[-1]


def test_certificate_contains_article_24_content(client):
    donation_id = make_donation(client)
    # Consultar no emite
    assert "Emitir certificado" in client.get(f"/donaciones/{donation_id}/certificado").get_data(as_text=True)
    response = issue(client, donation_id)
    assert response.status_code == 302
    html = client.get(f"/donaciones/{donation_id}/certificado").get_data(as_text=True)
    # a) NIF e identificación de donante y entidad (completos)
    assert "99000001C" in html and "Marta Ruiz Peña" in html
    assert "G99123457" in html and "Fundación Umbral" in html
    # b) mención del artículo 16
    assert "artículo 16 de la Ley 49/2002" in html
    # c) fecha e importe
    assert "10 de marzo de 2026" in html and "1.250,75 €" in html
    # e) destino
    assert "Mentoría y orientación laboral" in html
    # f) irrevocable
    assert "carácter irrevocable" in html
    # R4.2 y R4.4
    assert "UMB-2026-0001" in html
    assert "No tiene validez fiscal" in html


def test_certificate_numbering_is_sequential_and_stable(client):
    first = make_donation(client)
    issue(client, first)
    issue(client, first)  # reemitir no renumera
    from test_donors import create_donor
    location = create_donor(client, nif="99000002K", name="Jon Arrieta").headers["Location"]
    second_donor = location.rstrip("/").split("/")[-1]
    second = post_donation(client, second_donor).headers["Location"].rstrip("/").split("/")[-1]
    issue(client, second)
    assert "UMB-2026-0001" in client.get(f"/donaciones/{first}/certificado").get_data(as_text=True)
    assert "UMB-2026-0002" in client.get(f"/donaciones/{second}/certificado").get_data(as_text=True)


def test_certificate_blocked_when_entity_not_eligible(client, app):
    donation_id = make_donation(client)
    with app.app_context():
        from umbral.db import get_db
        db = get_db()
        db.execute("UPDATE entity SET beneficiary_art16 = 0")
        db.commit()
    html = client.get(f"/donaciones/{donation_id}/certificado").get_data(as_text=True)
    assert "No se puede" in html and "artículo 16" in html
    issue(client, donation_id)
    with app.app_context():
        from umbral.db import get_db
        assert get_db().execute("SELECT COUNT(*) FROM certificates").fetchone()[0] == 0


def test_unknown_donation_404(client):
    assert client.get("/donaciones/999/certificado").status_code == 404
