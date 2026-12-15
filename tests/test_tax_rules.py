import pytest
from test_donations import donor_id, post_donation
from test_donors import csrf

from umbral.tax_rules import UnsupportedYear, is_recurrent, model_182_rate, percent_of, simulate


def euros(sim):
    return sim.deduction_cents


# ---------- IRPF (art. 19) ----------

def test_irpf_below_first_tranche():
    sim = simulate("irpf", 2026, 10_000)  # 100 €
    assert euros(sim) == 8_000  # 80 %
    assert sim.effective_cost_cents == 2_000


def test_irpf_exactly_250():
    assert euros(simulate("irpf", 2025, 25_000)) == 20_000


def test_irpf_two_tranches():
    sim = simulate("irpf", 2026, 40_000)  # 400 €: 250 × 80 % + 150 × 40 %
    assert [line[3] for line in sim.lines] == [20_000, 6_000]
    assert euros(sim) == 26_000


def test_irpf_recurrent_rate_only_above_250():
    sim = simulate("irpf", 2026, 40_000, recurrent=True)  # 250 × 80 % + 150 × 45 %
    assert euros(sim) == 20_000 + 6_750
    assert euros(simulate("irpf", 2026, 20_000, recurrent=True)) == 16_000  # por debajo de 250 no cambia


def test_irpf_limit_10_percent_of_base_liquidable():
    sim = simulate("irpf", 2026, 500_000, limit_base_cents=2_000_000)  # 5.000 € con base liquidable de 20.000 €
    assert sim.limit_cents == 200_000 and sim.base_cents == 200_000 and sim.excess_cents == 300_000
    assert euros(sim) == 20_000 + percent_of(175_000, 40)


def test_irpf_limit_not_reached():
    sim = simulate("irpf", 2026, 10_000, limit_base_cents=3_000_000)
    assert sim.excess_cents == 0 and sim.base_cents == 10_000


# ---------- Impuesto sobre Sociedades (art. 20) ----------

def test_is_general_and_recurrent():
    assert euros(simulate("is", 2026, 100_000)) == 40_000
    assert euros(simulate("is", 2026, 100_000, recurrent=True)) == 50_000


def test_is_limit_15_percent_of_base_imponible():
    sim = simulate("is", 2024, 1_000_000, limit_base_cents=4_000_000)  # 10.000 € con base imponible de 40.000 €
    assert sim.base_cents == 600_000 and sim.excess_cents == 400_000
    assert euros(sim) == 240_000
    assert any("10 períodos" in note for note in sim.notes)


# ---------- Ejercicios y redondeo ----------

@pytest.mark.parametrize("year", [2019, 2023, 2027])
def test_unsupported_years_are_rejected(year):
    with pytest.raises(UnsupportedYear):
        simulate("irpf", year, 10_000)


def test_rounding_half_up_to_cent():
    assert percent_of(1, 40) == 0       # 0,4 céntimos
    assert percent_of(5, 45) == 2       # 2,25 → 2
    assert percent_of(3, 50) == 2       # 1,5 → 2 (mitad hacia arriba)
    assert euros(simulate("irpf", 2026, 25_001, recurrent=True)) == 20_000 + 0  # 1 céntimo × 45 % = 0,45 → 0


def test_invalid_inputs():
    with pytest.raises(ValueError):
        simulate("irpf", 2026, 0)
    with pytest.raises(ValueError):
        simulate("iva", 2026, 100)


# ---------- Recurrencia ----------

@pytest.mark.parametrize("totals,expected", [
    ({2024: 100, 2025: 100, 2026: 100}, True),
    ({2024: 100, 2025: 150, 2026: 200}, True),
    ({2024: 100, 2025: 90, 2026: 200}, False),   # baja de 2024 a 2025
    ({2024: 100, 2025: 150, 2026: 120}, False),  # baja de 2025 a 2026
    ({2025: 100, 2026: 100}, False),             # falta 2024
    ({2024: 100, 2026: 100}, False),             # falta 2025
])
def test_is_recurrent(totals, expected):
    assert is_recurrent(totals, 2026) is expected


def test_model_182_rate():
    assert model_182_rate("fisica", False) == 40 and model_182_rate("fisica", True) == 45
    assert model_182_rate("juridica", False) == 40 and model_182_rate("juridica", True) == 50


# ---------- Interfaz ----------

def test_simulator_page_calculates(client):
    token = csrf(client, "/fiscal/simulador")
    response = client.post("/fiscal/simulador", data={"regime": "irpf", "year": "2026", "amount": "400",
                                                      "recurrent": "", "limit_base": "", "csrf_token": token})
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "260,00 €" in html and "140,00 €" in html  # deducción y coste efectivo
    assert "orientativa" in html


def test_simulator_rejects_old_year_and_bad_amount(client):
    token = csrf(client, "/fiscal/simulador")
    response = client.post("/fiscal/simulador", data={"regime": "irpf", "year": "2020", "amount": "abc",
                                                      "limit_base": "", "csrf_token": token})
    assert response.status_code == 422


def test_simulator_prefills_from_donor_history(client):
    did = donor_id(client)
    for year, amount in ((2024, "100"), (2025, "100"), (2026, "120")):
        post_donation(client, did, date=f"{year}-03-01", amount=amount)
    html = client.get(f"/fiscal/simulador?donante={did}&anio=2026").get_data(as_text=True)
    assert 'value="120,00"' in html
    assert "Cumple la condición de recurrencia" in html and 'name="recurrent" value="1" checked' in html


def test_irpf_limit_notes_cite_verified_articles():
    sim = simulate("irpf", 2026, 500_000, limit_base_cents=2_000_000)
    notes = " ".join(sim.notes)
    assert "art. 68.3" in notes and "art. 69.1" in notes
    assert "ejercicios siguientes" in notes  # el exceso no se arrastra en el IRPF
