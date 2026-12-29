"""Calculs de performance pour les trois séries MarketPulse."""

from dataclasses import dataclass

import pandas as pd

from src.data.data_format import TICKERS


@dataclass(frozen=True)
class Metrics:
    """Indicateurs par date, en base 100, pourcentages et points de pourcentage."""

    base100: pd.DataFrame
    returns_pct: pd.DataFrame
    cumulative_pct: pd.DataFrame
    relative_pp: pd.DataFrame


def calculate_metrics(prices: pd.DataFrame) -> Metrics:
    """Calcule les indicateurs sur des clôtures communes déjà nettoyées.

    La première ligne de la période choisie sert de référence. Le premier
    rendement est manquant. Les écarts sont exprimés face au CAC 40.
    """
    if not isinstance(prices.index, pd.DatetimeIndex):
        raise ValueError("Un index de dates est requis.")
    if prices.index.hasnans or not prices.index.is_unique:
        raise ValueError("Les dates doivent être renseignées et uniques.")
    if not prices.index.is_monotonic_increasing:
        raise ValueError("Les dates doivent être triées.")
    if len(prices) < 2:
        raise ValueError("Au moins deux dates communes sont nécessaires.")
    if not prices.columns.is_unique or any(t not in prices.columns for t in TICKERS):
        raise ValueError("Les trois séries MarketPulse sont nécessaires.")

    values = prices.loc[:, TICKERS].astype(float)
    infinite = values.isin([float("inf"), float("-inf")]).any().any()
    if values.isna().any().any() or infinite or (values <= 0).any().any():
        raise ValueError("Les clôtures doivent être finies et strictement positives.")

    ratio = values.div(values.iloc[0])
    base100 = ratio * 100
    cumulative_pct = (ratio - 1) * 100
    returns_pct = (values.div(values.shift(1)) - 1) * 100
    relative_pp = cumulative_pct[TICKERS[:2]].sub(cumulative_pct["^FCHI"], axis=0)

    return Metrics(base100, returns_pct, cumulative_pct, relative_pp)
