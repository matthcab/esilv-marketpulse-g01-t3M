import pytest

from providers.bloomberg_provider import (
    fetch_bloomberg_prices,
    normalize_bloomberg_history,
)


def make_series(canonical_ticker="AAPL", observations=None):
    return {
        "canonical_ticker": canonical_ticker,
        "provider_identifier": "AAPL US Equity",
        "observations": observations or [],
    }


def make_observation(date, close, volume):
    return {
        "observation_date": date,
        "open_value": close,
        "high_value": close,
        "low_value": close,
        "close_value": close,
        "volume_value": volume,
    }


# Cas 1 - cas nominal: the sample is turned into canonical MarketPulse rows.
def test_fetch_bloomberg_prices_returns_canonical_rows():
    rows = fetch_bloomberg_prices("AAPL")

    assert len(rows) == 21
    assert set(rows[0]) == {"date", "ticker", "open", "high", "low", "close", "volume"}
    assert rows[0]["ticker"] == "AAPL"


# Cas 2 - valeur connue: first and last SP500 closes of the approved sample.
def test_fetch_bloomberg_prices_known_sp500_closes():
    rows = fetch_bloomberg_prices("SP500")

    assert rows[0]["close"] == pytest.approx(6600.0)
    assert rows[-1]["close"] == pytest.approx(6742.0)
    assert rows[0]["ticker"] == "SP500"


# Cas 3 - cas limite: integer JSON prices become floats, a zero volume stays 0.
def test_normalize_bloomberg_history_converts_integer_values():
    series = make_series(observations=[make_observation("2026-09-01", 250, 0)])

    rows = normalize_bloomberg_history(series, "AAPL")

    assert rows[0]["close"] == 250.0
    assert isinstance(rows[0]["close"], float)
    assert rows[0]["volume"] == 0


# Cas 4 - cas d'erreur: a series for another ticker is rejected.
def test_normalize_bloomberg_history_rejects_wrong_ticker():
    series = make_series(canonical_ticker="SP500")

    with pytest.raises(ValueError):
        normalize_bloomberg_history(series, "AAPL")
