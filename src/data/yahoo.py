"""Récupération des clôtures sur Yahoo Finance (T5)."""

import pandas as pd
import yfinance as yf

from src.data.cleaning import DataError, check_period, clean_prices
from src.data.data_format import TICKERS


def download_prices(start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    """Télécharge les clôtures `Close` au format T4. La date `end` est exclue."""
    try:
        raw = yf.download(
            TICKERS, start=start, end=end, auto_adjust=False, progress=False
        )
    except Exception as error:
        raise DataError(f"Yahoo Finance est indisponible : {error}") from error

    # yfinance ne lève pas toujours d'erreur : il peut renvoyer un tableau vide.
    if raw is None or raw.empty:
        raise DataError("Yahoo Finance n'a renvoyé aucune donnée.")

    # Les colonnes sont du type (champ, ticker) : on garde seulement Close.
    if "Close" not in raw.columns.get_level_values(0):
        raise DataError("Yahoo Finance n'a pas renvoyé le champ Close.")
    close = raw["Close"].copy()

    # Si les dates ont un fuseau horaire, on les ramène à la date de séance à Paris.
    if close.index.tz is not None:
        close.index = close.index.tz_convert("Europe/Paris").tz_localize(None)
    close.index = close.index.normalize()
    close.index.name = "date"
    close.columns.name = None

    # Un ticker absent devient une colonne vide, que clean_prices signale.
    return close.reindex(columns=TICKERS)


def session_end(now: pd.Timestamp) -> pd.Timestamp:
    """Borne de fin (exclue) pour s'arrêter à la dernière séance terminée.

    Euronext Paris ferme à 17h30. À partir de 18h (heure de Paris), on garde
    la séance du jour ; avant, elle peut être en cours, donc on l'exclut.
    """
    today = now.normalize()
    if now.hour >= 18:
        return today + pd.Timedelta(days=1)
    return today


def get_prices(months: int = 12, now=None) -> tuple[pd.DataFrame, list[str]]:
    """Récupère `months` mois de clôtures propres et alignées.

    Renvoie les prix au format T4 et les avertissements. Lève DataError en cas
    de problème. `now` est l'heure de Paris (par défaut, maintenant).
    """
    if now is None:
        now = pd.Timestamp.now(tz="Europe/Paris").tz_localize(None)
    end = session_end(pd.Timestamp(now))
    start = end - pd.DateOffset(months=months)

    prices, warnings = clean_prices(download_prices(start, end))
    warnings += check_period(prices, start, end)
    return prices, warnings
