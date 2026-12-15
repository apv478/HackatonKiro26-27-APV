from datetime import date

import pytest

from umbral.validators import (ValidationError, is_valid_cif, is_valid_dni, is_valid_nie,
                               mask_nif, parse_amount, parse_date, validate_nif,
                               validate_postal_code)


@pytest.mark.parametrize("nif", ["99000001C", "99000010Y", "12345678Z"])
def test_valid_dni(nif):
    assert is_valid_dni(nif)


@pytest.mark.parametrize("nif", ["99000001A", "9900001C", "ABCDEFGHI"])
def test_invalid_dni(nif):
    assert not is_valid_dni(nif)


def test_nie():
    assert is_valid_nie("Z9900001R") and is_valid_nie("Y9900002B")
    assert not is_valid_nie("Z9900001A")


@pytest.mark.parametrize("nif", ["G99123457", "G9912345G", "B99000010", "B99000028"])
def test_valid_cif(nif):
    assert is_valid_cif(nif)


@pytest.mark.parametrize("nif", ["G99123456", "B9900001J", "I99000010", "B99000011"])
def test_invalid_cif(nif):
    assert not is_valid_cif(nif)


def test_validate_nif_normalizes_and_checks_kind():
    assert validate_nif(" 99000001-c ", "fisica") == "99000001C"
    with pytest.raises(ValidationError, match="letra"):
        validate_nif("99000001A", "fisica")
    with pytest.raises(ValidationError):
        validate_nif("99000001C", "juridica")
    with pytest.raises(ValidationError):
        validate_nif("", "fisica")


def test_mask_nif():
    assert mask_nif("99000001C") == "****0001C"


@pytest.mark.parametrize("text,cents", [
    ("50", 5000), ("50,5", 5050), ("1.250,75", 125075), ("1.250", 125000),
    ("50.25", 5025), ("0,01", 1), ("1000000", 100_000_000), ("75 €", 7500),
])
def test_parse_amount(text, cents):
    assert parse_amount(text) == cents


@pytest.mark.parametrize("text", ["", "0", "-5", "abc", "10,555", "1000000,01", "NaN", "inf"])
def test_parse_amount_rejects(text):
    with pytest.raises(ValidationError):
        parse_amount(text)


def test_parse_date():
    today = date(2026, 12, 15)
    assert parse_date("2026-12-15", today=today) == today
    with pytest.raises(ValidationError, match="posterior"):
        parse_date("2026-12-16", today=today)
    with pytest.raises(ValidationError):
        parse_date("15/12/2026", today=today)


def test_postal_code():
    assert validate_postal_code("50001") == "50001"
    for bad in ("5000", "99001", "abcde"):
        with pytest.raises(ValidationError):
            validate_postal_code(bad)
