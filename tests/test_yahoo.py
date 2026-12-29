"""Tests de src/data/yahoo.py sans appel réseau : yf.download est remplacé."""

import pandas as pd
import pytest

from src.data import yahoo
from src.data.cleaning import DataError
from src.data.data_format import TICKERS

DATES = pd.to_datetime(["2026-01-02", "2026-01-05", "2026-01-06"])


def fake_yahoo(closes):
    """Imite la réponse de yf.download : colonnes (champ, ticker)."""
    close = pd.DataFrame(closes, index=DATES)
    return pd.concat({"Adj Close": close * 0.9, "Close": close}, axis=1)


def use_fake(monkeypatch, result):
    calls = {}

    def fake_download(tickers, **kwargs):
        calls.update(kwargs)
        if isinstance(result, Exception):
            raise result
        return result

    monkeypatch.setattr(yahoo.yf, "download", fake_download)
    return calls


def test_get_prices(monkeypatch):
    calls = use_fake(
        monkeypatch,
        fake_yahoo(
            {
                "BNP.PA": [50, 51, 53],
                "GLE.PA": [40, 39, 39],
                "^FCHI": [8000, 8040, 8100],
            }
        ),
    )
    prices, warnings = yahoo.get_prices(months=1, now="2026-01-07")

    assert calls["auto_adjust"] is False
    assert list(prices.columns) == TICKERS
    assert prices.index.name == "date"
    # On garde bien Close et pas Adj Close.
    assert prices["BNP.PA"].tolist() == [50, 51, 53]
    # Un mois demandé mais seulement 3 séances : la période est signalée.
    assert "Historique incomplet" in warnings[0]


def test_timezone_is_converted_to_paris(monkeypatch):
    raw = fake_yahoo(
        {"BNP.PA": [50, 51, 53], "GLE.PA": [40, 39, 39], "^FCHI": [1, 2, 3]}
    )
    # 23h UTC le 1er janvier = 0h à Paris le 2 janvier.
    raw.index = (DATES - pd.Timedelta(hours=1)).tz_localize("UTC")
    use_fake(monkeypatch, raw)

    prices = yahoo.download_prices(DATES[0], DATES[-1])

    assert prices.index.tz is None
    assert prices.index[0] == pd.Timestamp("2026-01-02")


def test_unknown_ticker_raises(monkeypatch):
    nan = float("nan")
    use_fake(
        monkeypatch,
        fake_yahoo({"BNP.PA": [50, 51, 53], "GLE.PA": [nan] * 3, "^FCHI": [1, 2, 3]}),
    )

    with pytest.raises(DataError, match="GLE.PA"):
        yahoo.get_prices(now="2026-01-07")


def test_missing_close_field_raises(monkeypatch):
    raw = fake_yahoo(
        {"BNP.PA": [50, 51, 53], "GLE.PA": [40, 39, 39], "^FCHI": [1, 2, 3]}
    )
    use_fake(monkeypatch, raw.drop(columns="Close", level=0))

    with pytest.raises(DataError, match="Close"):
        yahoo.get_prices(now="2026-01-07")


def test_empty_answer_raises(monkeypatch):
    use_fake(monkeypatch, pd.DataFrame())

    with pytest.raises(DataError, match="aucune donnée"):
        yahoo.get_prices(now="2026-01-07")


def test_network_error_raises(monkeypatch):
    use_fake(monkeypatch, ConnectionError("pas de réseau"))

    with pytest.raises(DataError, match="indisponible"):
        yahoo.get_prices(now="2026-01-07")


def test_today_excluded_before_close():
    # À 15h, la séance du 7 janvier est en cours : on s'arrête au 6.
    end = yahoo.session_end(pd.Timestamp("2026-01-07 15:00"))
    assert end == pd.Timestamp("2026-01-07")


def test_today_included_after_close(monkeypatch):
    # À 18h30, la séance du 7 janvier est terminée : on la garde.
    calls = use_fake(
        monkeypatch,
        fake_yahoo(
            {"BNP.PA": [50, 51, 53], "GLE.PA": [40, 39, 39], "^FCHI": [1, 2, 3]}
        ),
    )
    yahoo.get_prices(now="2026-01-07 18:30")

    # yfinance exclut la date `end`, donc end = 8 janvier pour inclure le 7.
    assert calls["end"] == pd.Timestamp("2026-01-08")
