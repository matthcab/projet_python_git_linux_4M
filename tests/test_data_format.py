from pathlib import Path

import pandas as pd
import pytest

from src.data.data_format import TICKERS, load_prices

FIXTURES = Path(__file__).parent / "fixtures"


def test_complete():
    df = load_prices(FIXTURES / "complete.csv")

    assert list(df.columns) == TICKERS
    assert len(df) == 4
    assert not df.isna().any().any()
    # Mêmes prix de départ et d'arrivée que l'exemple du cadrage.
    assert df.iloc[0].tolist() == [50.0, 40.0, 8000.0]
    assert df.iloc[-1].tolist() == [55.0, 38.0, 8160.0]


def test_missing_date():
    df = load_prices(FIXTURES / "missing_date.csv")

    # Une seule valeur manque : GLE.PA le 5 janvier.
    assert df.isna().sum().sum() == 1
    assert pd.isna(df.loc["2026-01-05", "GLE.PA"])


def test_empty():
    df = load_prices(FIXTURES / "empty.csv")

    assert df.empty
    assert list(df.columns) == TICKERS
    assert pd.api.types.is_datetime64_any_dtype(df.index)


def test_wrong_columns(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("date,BNP.PA\n2026-01-02,50.00\n")

    with pytest.raises(ValueError):
        load_prices(bad)
