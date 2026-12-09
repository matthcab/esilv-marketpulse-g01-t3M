from analytics import align_series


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
