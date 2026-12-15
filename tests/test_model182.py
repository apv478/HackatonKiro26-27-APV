import csv
import io

from test_donations import donor_id, post_donation
from test_donors import create_donor, csrf

from umbral.model182 import AUXILIARY_NOTICE, CSV_COLUMNS, build_record, normalize_name, rate_field


def donor_row(**overrides):
    return {"id": 1, "kind": "fisica", "name": "Marta Ruiz Peña", "nif": "99000001C", "postal_code": "50008",
            **overrides}


def test_normalize_name_and_rate_field():
    assert normalize_name("Yasmín El Amrani-Ortiz") == "YASMIN EL AMRANI ORTIZ"
    assert normalize_name("Peña, Íñigo") == "PEÑA IÑIGO"
    assert rate_field(40) == "04000" and rate_field(45) == "04500"


def test_record_fields_for_regular_donor():
    record = build_record(donor_row(), 2026, {2026: 125_075})
    assert record.province_code == "50"
    assert record.nature == "F" and record.recurrence == "2"
    assert record.rate == "04000"
    assert record.amount_field == "0000000125075"
    assert record.errors == []


def test_record_recurrence_and_corporate_rate():
    record = build_record(donor_row(kind="juridica", nif="B99000010", name="Talleres Cierzo, S.L."), 2026,
                          {2024: 50_000, 2025: 50_000, 2026: 60_000})
    assert record.recurrence == "1" and record.rate == "05000" and record.nature == "J"


def test_small_individual_donation_uses_first_tranche_with_warning():
    record = build_record(donor_row(), 2026, {2026: 10_000})
    assert record.rate == "08000"
    assert any("250 €" in w for w in record.warnings)


def test_incomplete_records_report_errors():
    record = build_record(donor_row(nif="99000001A", postal_code="99000", name="  "), 2026, {})
    assert "NIF del declarado no válido." in record.errors
    assert any("provincia" in e for e in record.errors)
    assert any("nombre" in e for e in record.errors)
    assert any("importe" in e for e in record.errors)


def export(client, year):
    return client.post("/fiscal/modelo-182", data={"anio": str(year), "csrf_token": csrf(client, "/entidad")})


def test_export_selects_year_and_is_labelled_auxiliary(client):
    did = donor_id(client)
    post_donation(client, did, date="2026-02-01", amount="100")
    post_donation(client, did, date="2026-05-01", amount="200")
    post_donation(client, did, date="2025-05-01", amount="999")
    other = create_donor(client, nif="B99000010", name="Talleres Cierzo, S.L.", kind="juridica").headers["Location"]
    post_donation(client, other.rstrip("/").split("/")[-1], date="2026-03-01", amount="1.000")

    response = export(client, 2026)
    assert response.status_code == 200
    assert "AUXILIAR" in response.headers["Content-Disposition"]
    assert response.headers["Cache-Control"] == "no-store"
    rows = list(csv.reader(io.StringIO(response.get_data(as_text=True).lstrip("﻿")), delimiter=";"))
    assert rows[0] == [AUXILIARY_NOTICE]
    assert tuple(rows[1]) == CSV_COLUMNS
    data = {row[2]: row for row in rows[2:]}
    assert set(data) == {"99000001C", "B99000010"}
    assert data["99000001C"][7] == "0000000030000"  # solo 2026: 300 €
    assert data["99000001C"][11] == "2"               # dos donaciones
    assert data["B99000010"][9] == "J" and data["B99000010"][6] == "04000"


def test_export_blocked_when_records_have_errors(client, app):
    did = donor_id(client)
    post_donation(client, did, date="2026-02-01", amount="100")
    with app.app_context():
        from umbral.db import get_db
        db = get_db()
        db.execute("UPDATE donors SET nif = '99000001A'")
        db.commit()
    page = client.get("/fiscal/modelo-182?anio=2026").get_data(as_text=True)
    assert "NIF del declarado no válido" in page and "Descargar CSV" not in page
    response = export(client, 2026)
    assert response.status_code == 302


def test_export_empty_year_and_csrf(client):
    assert "No hay donaciones en 2020" in client.get("/fiscal/modelo-182?anio=2020").get_data(as_text=True)
    assert export(client, 2020).status_code == 302
    assert client.post("/fiscal/modelo-182", data={"anio": "2026"}).status_code == 400


def test_preview_masks_nif(client):
    did = donor_id(client)
    post_donation(client, did, date="2026-02-01", amount="100")
    page = client.get("/fiscal/modelo-182?anio=2026").get_data(as_text=True)
    assert "****0001C" in page and "99000001C" not in page
