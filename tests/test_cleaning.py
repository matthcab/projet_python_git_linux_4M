from pathlib import Path

import pandas as pd
import pytest

from src.data.cleaning import DataError, check_period, clean_prices
from src.data.data_format import TICKERS, load_prices

FIXTURES = Path(__file__).parent / "fixtures"


def make_prices(rows):
    """Petit tableau au format T4 : rows = [(date, bnp, gle, cac), ...]."""
    df = pd.DataFrame(rows, columns=["date", *TICKERS])
    df["date"] = pd.to_datetime(df["date"])
    return df.set_index("date")


def test_complete_is_unchanged():
    raw = load_prices(FIXTURES / "complete.csv")
    prices, warnings = clean_prices(raw)

    pd.testing.assert_frame_equal(prices, raw)
    assert warnings == []


def test_missing_date_is_removed():
    prices, warnings = clean_prices(load_prices(FIXTURES / "missing_date.csv"))

    assert len(prices) == 3
    assert pd.Timestamp("2026-01-05") not in prices.index
    assert "2026-01-05" in warnings[0]


def test_empty_raises():
    with pytest.raises(DataError, match="Aucune donnée"):
        clean_prices(load_prices(FIXTURES / "empty.csv"))


def test_dates_are_sorted():
    raw = make_prices([("2026-01-05", 51, 39, 8040), ("2026-01-02", 50, 40, 8000)])
    prices, _ = clean_prices(raw)

    assert prices.index.is_monotonic_increasing


def test_identical_duplicate_is_merged():
    raw = make_prices(
        [
            ("2026-01-02", 50, 40, 8000),
            ("2026-01-02", 50, 40, 8000),
            ("2026-01-05", 51, 39, 8040),
        ]
    )
    prices, warnings = clean_prices(raw)

    assert len(prices) == 2
    assert warnings == []


def test_contradictory_duplicate_is_removed():
    raw = make_prices(
        [
            ("2026-01-02", 50, 40, 8000),
            ("2026-01-05", 51, 39, 8040),
            ("2026-01-05", 52, 39, 8040),
            ("2026-01-06", 53, 39, 8100),
        ]
    )
    prices, warnings = clean_prices(raw)

    assert pd.Timestamp("2026-01-05") not in prices.index
    assert "contradictoires" in warnings[0]


def test_non_positive_price_is_removed():
    raw = make_prices(
        [
            ("2026-01-02", 50, 40, 8000),
            ("2026-01-05", 0, 39, 8040),
            ("2026-01-06", 53, -1, 8100),
            ("2026-01-07", 55, 38, 8160),
        ]
    )
    prices, _ = clean_prices(raw)

    assert prices.index.strftime("%Y-%m-%d").tolist() == ["2026-01-02", "2026-01-07"]


def test_infinite_price_is_removed():
    raw = make_prices(
        [
            ("2026-01-02", 50, 40, 8000),
            ("2026-01-05", float("inf"), 39, 8040),
            ("2026-01-06", 53, 39, float("-inf")),
            ("2026-01-07", 55, 38, 8160),
        ]
    )
    prices, warnings = clean_prices(raw)

    assert prices.index.strftime("%Y-%m-%d").tolist() == ["2026-01-02", "2026-01-07"]
    assert "2026-01-05" in warnings[0]


def test_missing_series_raises():
    raw = load_prices(FIXTURES / "complete.csv").drop(columns="GLE.PA")

    with pytest.raises(DataError, match="GLE.PA"):
        clean_prices(raw)


def test_less_than_two_dates_raises():
    raw = make_prices([("2026-01-02", 50, 40, 8000), ("2026-01-05", 51, None, 8040)])

    with pytest.raises(DataError, match="Moins de deux dates"):
        clean_prices(raw)


def test_check_period():
    prices = load_prices(FIXTURES / "complete.csv")

    # La période demandée correspond aux données : pas d'avertissement.
    ok = check_period(prices, pd.Timestamp("2026-01-01"), pd.Timestamp("2026-01-08"))
    assert ok == []

    # On demande un an, mais les données ne couvrent que quelques jours.
    late = check_period(prices, pd.Timestamp("2025-01-08"), pd.Timestamp("2026-01-08"))
    assert "Historique incomplet" in late[0]
