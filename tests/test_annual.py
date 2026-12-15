from test_donations import donor_id, post_donation
from test_donors import create_donor, csrf


def issue_annual(client, did, year):
    token = csrf(client, "/entidad")
    return client.post(f"/certificados-anuales/{did}/{year}", data={"csrf_token": token})


def annual_html(client, did, year):
    return client.get(f"/certificados-anuales/{did}/{year}").get_data(as_text=True)


def donor_with_donations(client):
    did = donor_id(client)
    post_donation(client, did, date="2026-02-01", amount="100", purpose="Mentoría y orientación laboral")
    post_donation(client, did, date="2026-06-15", amount="50,25", purpose="Becas de transporte y material formativo")
    post_donation(client, did, date="2025-12-31", amount="999")  # otro ejercicio
    return did


def test_annual_certificate_sums_only_the_selected_year(client):
    did = donor_with_donations(client)
    assert issue_annual(client, did, 2026).status_code == 302
    html = annual_html(client, did, 2026)
    assert "150,25 €" in html
    assert "ciento cincuenta euros con veinticinco céntimos" in html
    assert "2 donaciones" in html
    assert "999,00 €" not in html
    # Desglose con fecha, importe y destino de cada donación
    assert "1 de febrero de 2026" in html and "15 de junio de 2026" in html
    assert "Becas de transporte y material formativo" in html


def test_annual_certificate_article_24_content(client):
    did = donor_with_donations(client)
    issue_annual(client, did, 2026)
    html = annual_html(client, did, 2026)
    assert "99000001C" in html and "G99123457" in html
    assert "artículo 16 de la Ley 49/2002" in html
    assert "carácter irrevocable" in html
    assert "ejercicio 2026" in html
    assert "No tiene validez fiscal" in html


def test_annual_numbering_is_per_year_and_stable_on_reprint(client):
    did = donor_with_donations(client)
    issue_annual(client, did, 2026)
    issue_annual(client, did, 2026)  # reimpresión: no crea otro número
    issue_annual(client, did, 2025)
    other = create_donor(client, nif="99000002K", name="Jon Arrieta").headers["Location"].rstrip("/").split("/")[-1]
    post_donation(client, other, date="2026-03-03", amount="20")
    issue_annual(client, other, 2026)
    assert "UMB-AN-2026-0001" in annual_html(client, did, 2026)
    assert "UMB-AN-2025-0001" in annual_html(client, did, 2025)
    assert "UMB-AN-2026-0002" in annual_html(client, other, 2026)
    listing = client.get("/certificados-anuales").get_data(as_text=True)
    assert listing.count("UMB-AN-2026-0001") == 1


def test_donor_without_donations_in_year(client, app):
    did = donor_with_donations(client)
    html = annual_html(client, did, 2024)
    assert "Sin donaciones en 2024" in html
    issue_annual(client, did, 2024)
    with app.app_context():
        from umbral.db import get_db
        assert get_db().execute("SELECT COUNT(*) FROM annual_certificates").fetchone()[0] == 0


def test_annual_certificate_warns_when_donations_change_after_issue(client):
    did = donor_with_donations(client)
    issue_annual(client, did, 2026)
    post_donation(client, did, date="2026-09-01", amount="10")
    html = annual_html(client, did, 2026)
    assert "han cambiado las donaciones" in html
    assert "UMB-AN-2026-0001" in html


def test_annual_requires_csrf_and_known_donor(client):
    did = donor_with_donations(client)
    assert client.post(f"/certificados-anuales/{did}/2026").status_code == 400
    assert client.get("/certificados-anuales/999/2026").status_code == 404


def test_annual_index_redirects_to_selection(client):
    did = donor_with_donations(client)
    response = client.get(f"/certificados-anuales?donante={did}&anio=2026")
    assert response.status_code == 302
    assert response.headers["Location"].endswith(f"/certificados-anuales/{did}/2026")


def test_breakdown_column_headers_are_not_forced_to_40_percent(client):
    # Regresión (auditoría de release): `.cert-table th { width: 40% }` estrechaba la columna «Destino».
    css = client.get("/static/css/umbral.css").get_data(as_text=True)
    assert '.cert-table th[scope="row"] { width: 40%; }' in css
    assert ".cert-table th { width: 40%" not in css
