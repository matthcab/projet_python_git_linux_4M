"""Format commun des données de MarketPulse (voir docs/DATA_FORMAT.md)."""

from pathlib import Path

import pandas as pd

# Les trois séries du projet, dans l'ordre des colonnes du CSV.
TICKERS = ["BNP.PA", "GLE.PA", "^FCHI"]
COLUMNS = ["date", *TICKERS]


def load_prices(path: str | Path) -> pd.DataFrame:
    """Lit un CSV au format MarketPulse.

    Renvoie un DataFrame avec la date en index et une colonne de clôture
    par ticker. Une case vide devient NaN : c'est le nettoyage (T5) qui
    décide ensuite quoi en faire.
    """
    df = pd.read_csv(path, dtype={ticker: "float64" for ticker in TICKERS})

    # On refuse un fichier qui n'a pas exactement les colonnes prévues.
    if list(df.columns) != COLUMNS:
        raise ValueError(f"Colonnes attendues {COLUMNS}, reçues {list(df.columns)}")

    # Conversion explicite : sinon un fichier vide garde des dates en texte.
    df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d")
    return df.set_index("date")
