"""Nettoyage et alignement des trois séries (T5)."""

import pandas as pd

from src.data.data_format import TICKERS


class DataError(Exception):
    """Données inutilisables : le dashboard affiche l'erreur et masque les résultats."""


def clean_prices(raw: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Nettoie des clôtures au format T4 et garde seulement les dates communes.

    Renvoie les prix propres et la liste des avertissements à afficher.
    Lève DataError si une série manque ou s'il reste moins de deux dates.
    """
    if raw.empty:
        raise DataError("Aucune donnée reçue.")

    missing = [t for t in TICKERS if t not in raw.columns or raw[t].isna().all()]
    if missing:
        raise DataError(f"Série manquante : {', '.join(missing)}.")

    warnings = []
    df = raw[TICKERS].astype(float).sort_index()

    # Doublons : des lignes identiques sont fusionnées. Si elles se contredisent,
    # on ne sait pas laquelle est juste, donc on écarte la date.
    conflicts = [
        date
        for date, rows in df[df.index.duplicated(keep=False)].groupby(level=0)
        if len(rows.drop_duplicates()) > 1
    ]
    df = df[~df.index.duplicated()].drop(index=conflicts)
    if conflicts:
        warnings.append(
            f"Valeurs contradictoires, dates écartées : {_dates(conflicts)}."
        )

    # Un prix nul, négatif ou infini est invalide : on le traite comme une valeur
    # absente. (-inf est déjà exclu par df > 0, il reste à exclure +inf.)
    df = df.where((df > 0) & (df < float("inf")))

    # On ne garde que les dates où les trois séries ont une clôture valide.
    incomplete = df.index[df.isna().any(axis=1)]
    df = df.dropna()
    if len(incomplete) > 0:
        warnings.append(
            f"Clôture absente ou invalide, dates écartées : {_dates(incomplete)}."
        )

    if len(df) < 2:
        raise DataError(
            "Moins de deux dates communes : résultats impossibles à calculer."
        )

    return df, warnings


def check_period(
    prices: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp
) -> list[str]:
    """Avertit si les données couvrent nettement moins que la période demandée."""
    # Une semaine de marge pour les week-ends et les jours fériés.
    margin = pd.Timedelta(days=7)
    warnings = []
    if prices.index[0] - start > margin:
        warnings.append(
            f"Historique incomplet : début le {prices.index[0]:%Y-%m-%d} "
            f"au lieu du {start:%Y-%m-%d}."
        )
    if end - prices.index[-1] > margin:
        warnings.append(
            f"Historique incomplet : dernière séance le {prices.index[-1]:%Y-%m-%d}."
        )
    return warnings


def _dates(dates) -> str:
    return ", ".join(f"{d:%Y-%m-%d}" for d in dates)
