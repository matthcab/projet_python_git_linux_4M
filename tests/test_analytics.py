from pathlib import Path

import pandas as pd
import pytest

from src.analytics.metrics import calculate_metrics
from src.data.data_format import load_prices

FIXTURES = Path(__file__).parent / "fixtures"


def test_scope_example():
    prices = load_prices(FIXTURES / "complete.csv")
    result = calculate_metrics(prices)

    assert result.base100.iloc[0].tolist() == pytest.approx([100, 100, 100])
    assert result.base100.iloc[-1].tolist() == pytest.approx([110, 95, 102])
    assert result.cumulative_pct.iloc[-1].tolist() == pytest.approx([10, -5, 2])
    assert result.relative_pp.iloc[-1].tolist() == pytest.approx([8, -7])
    assert result.returns_pct.iloc[0].isna().all()
    assert result.returns_pct.iloc[1].tolist() == pytest.approx([2, -1.25, 0.5])


def test_recalculates_from_first_date_of_selected_period():
    prices = load_prices(FIXTURES / "complete.csv").iloc[1:]
    result = calculate_metrics(prices)

    assert result.base100.iloc[0].tolist() == pytest.approx([100, 100, 100])
    assert result.cumulative_pct.iloc[0].tolist() == pytest.approx([0, 0, 0])
    assert result.relative_pp.iloc[0].tolist() == pytest.approx([0, 0])
    assert result.returns_pct.iloc[0].isna().all()


@pytest.mark.parametrize("rows", [0, 1])
def test_rejects_too_short_window(rows):
    prices = load_prices(FIXTURES / "complete.csv").iloc[:rows]
    with pytest.raises(ValueError, match="deux dates"):
        calculate_metrics(prices)


@pytest.mark.parametrize("invalid", [float("nan"), float("inf"), 0, -1])
def test_rejects_invalid_closes(invalid):
    prices = load_prices(FIXTURES / "complete.csv")
    prices.iloc[1, 0] = invalid
    with pytest.raises(ValueError, match="clôtures"):
        calculate_metrics(prices)


def test_requires_all_three_series():
    prices = load_prices(FIXTURES / "complete.csv").drop(columns=["^FCHI"])
    with pytest.raises(ValueError, match="trois séries"):
        calculate_metrics(prices)


def test_rejects_duplicate_or_unsorted_dates():
    prices = load_prices(FIXTURES / "complete.csv")
    duplicated = pd.concat([prices.iloc[:1], prices])
    with pytest.raises(ValueError, match="uniques"):
        calculate_metrics(duplicated)
    with pytest.raises(ValueError, match="triées"):
        calculate_metrics(prices.iloc[::-1])
