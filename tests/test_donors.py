import re


def csrf(client, url):
    html = client.get(url).get_data(as_text=True)
    return re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)


DONOR = {
    "kind": "fisica", "name": "Marta Ruiz Peña", "nif": "99000001C",
    "address": "Calle Falsa, 1", "postal_code": "50001", "city": "Zaragoza",
    "province": "Zaragoza", "consent": "1",
}


def create_donor(client, **overrides):
    data = {**DONOR, **overrides, "csrf_token": csrf(client, "/donantes/nuevo")}
    return client.post("/donantes/nuevo", data=data)


def test_post_without_csrf_is_rejected(client):
    response = client.post("/donantes/nuevo", data=DONOR)
    assert response.status_code == 400


def test_create_donor_and_search(client):
    response = create_donor(client)
    assert response.status_code == 302
    listing = client.get("/donantes?q=marta").get_data(as_text=True)
    assert "Marta Ruiz Peña" in listing
    assert "****0001C" in listing and "99000001C" not in listing  # NIF oculto en listado
    assert "Marta" not in client.get("/donantes?q=zzz").get_data(as_text=True).split("<tbody>")[1]


def test_create_donor_requires_consent_and_valid_nif(client):
    response = create_donor(client, consent="", nif="99000001A")
    html = response.get_data(as_text=True)
    assert response.status_code == 422
    assert "La letra del NIF no es correcta" in html
    assert "Marca la casilla" in html
    assert 'aria-invalid="true"' in html


def test_duplicate_nif_rejected(client):
    create_donor(client)
    response = create_donor(client, name="Otra persona")
    assert response.status_code == 422
    assert "Ya hay un donante registrado" in response.get_data(as_text=True)


def test_edit_donor(client):
    location = create_donor(client).headers["Location"]
    donor_id = location.rstrip("/").split("/")[-1]
    token = csrf(client, f"/donantes/{donor_id}/editar")
    data = {**DONOR, "city": "Huesca", "csrf_token": token}
    response = client.post(f"/donantes/{donor_id}/editar", data=data, follow_redirects=True)
    assert "Huesca" in response.get_data(as_text=True)


def test_entity_save_and_validation(client):
    token = csrf(client, "/entidad")
    base = {"name": "Fundación Umbral", "nif": "G99123457", "address": "Calle del Umbral, 12",
            "postal_code": "50001", "city": "Zaragoza", "province": "Zaragoza",
            "law_49_2002": "1", "beneficiary_art16": "1", "signer_name": "Ana", "signer_role": "Secretaria",
            "csrf_token": token}
    assert client.post("/entidad", data=base).status_code == 302
    bad = client.post("/entidad", data={**base, "nif": "G99123456"})
    assert bad.status_code == 422


def test_security_headers(client):
    response = client.get("/")
    assert "default-src 'self'" in response.headers["Content-Security-Policy"]
    assert response.headers["X-Content-Type-Options"] == "nosniff"


def test_sql_injection_in_search_is_harmless(client):
    create_donor(client)
    response = client.get("/donantes?q=' OR 1=1 --")
    assert response.status_code == 200
    assert "Marta" not in response.get_data(as_text=True).split("<tbody>")[1]
