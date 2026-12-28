import pytest
from models import SERVICE_PACKAGES, ClientQuote
from validators import validate_inputs, get_package


def total(pkg, addons):
    q = ClientQuote("SQ-999", "a", "a@b.com", SERVICE_PACKAGES[pkg], addons)
    return q.calculate_totals()["grand_total"]


def test_prices():
    assert total("LOGO", []) == 28750
    assert total("LOGO", ["Stationery Set"]) == 37950
    assert total("BRAND", ["Rush Delivery"]) == 82800


def test_bad_budget():
    for b in ["abc", "-1", "nan"]:
        assert validate_inputs("SQ-999", "a", "a@b.com", b)


def test_unknown_package():
    with pytest.raises(ValueError):
        get_package("XYZ")
