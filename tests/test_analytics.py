import pytest

from analytics import (
    align_series,
    calculate_base_100,
    calculate_daily_returns,
    calculate_period_return,
    calculate_relative_performance,
)


@pytest.fixture
def prices():
    return [
        {"date": "2026-09-01", "ticker": "AAPL", "close": 250.0},
        {"date": "2026-09-02", "ticker": "AAPL", "close": 255.0},
        {"date": "2026-09-30", "ticker": "AAPL", "close": 266.2},
    ]


def test_period_return_known_value(prices):
    assert calculate_period_return(prices) == pytest.approx(6.48)


def test_calculate_base_100():
    prices = [
        {"date": "2026-09-01", "ticker": "AAPL", "close": 250.0},
        {"date": "2026-09-02", "ticker": "AAPL", "close": 275.0},
    ]

    result = calculate_base_100(prices)

    assert len(result) == 2
    assert result[0]["value"] == pytest.approx(100.0)
    assert result[1]["value"] == pytest.approx(110.0)


def test_align_series_keeps_common_dates_in_order():
    instrument_early = {"date": "2026-09-02", "ticker": "AAPL", "close": 250.0}
    instrument_late = {"date": "2026-09-04", "ticker": "AAPL", "close": 255.0}
    benchmark_early = {"date": "2026-09-02", "ticker": "SP500", "close": 6600.0}
    benchmark_late = {"date": "2026-09-04", "ticker": "SP500", "close": 6700.0}

    instrument_prices = [
        instrument_late,
        {"date": "2026-09-01", "ticker": "AAPL", "close": 248.0},
        instrument_early,
    ]
    benchmark_prices = [
        benchmark_late,
        {"date": "2026-09-03", "ticker": "SP500", "close": 6650.0},
        benchmark_early,
    ]

    assert align_series(instrument_prices, benchmark_prices) == (
        [instrument_early, instrument_late],
        [benchmark_early, benchmark_late],
    )


def test_align_series_returns_empty_series_without_common_dates():
    instrument_prices = [{"date": "2026-09-01", "ticker": "AAPL", "close": 248.0}]
    benchmark_prices = [{"date": "2026-09-02", "ticker": "SP500", "close": 6600.0}]

    assert align_series(instrument_prices, benchmark_prices) == ([], [])


def test_align_series_returns_empty_series_for_empty_instrument():
    benchmark_prices = [{"date": "2026-09-02", "ticker": "SP500", "close": 6600.0}]

    assert align_series([], benchmark_prices) == ([], [])


def test_relative_performance_is_in_percentage_points():
    assert calculate_relative_performance(6.48, 2.15) == pytest.approx(4.33)


def test_daily_returns_match_consecutive_closes():
    prices = [{"close": 100.0}, {"close": 110.0}, {"close": 99.0}]

    assert calculate_daily_returns(prices) == pytest.approx([10.0, -10.0])


def test_daily_returns_reject_zero_previous_close():
    prices = [{"close": 0.0}, {"close": 10.0}]

    with pytest.raises(ValueError, match="A previous close must be non-zero"):
        calculate_daily_returns(prices)
