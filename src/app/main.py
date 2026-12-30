"""Point d'entrée du dashboard : python -m src.app.main [--demo] (via scripts/run.sh)."""

import argparse
from pathlib import Path

import pandas as pd
from dash import Dash, Input, Output, dcc, html

from src.analytics.metrics import calculate_metrics
from src.app.dashboard import PAGE, build_error, build_results
from src.data.cleaning import DataError
from src.data.data_format import load_prices
from src.data.yahoo import get_prices

SAMPLE = Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "complete.csv"
PERIODS = [1, 3, 6, 12]
DEFAULT_PERIOD = 12


def load_data(months: int, demo: bool) -> tuple[pd.DataFrame, list[str], str]:
    """Renvoie les prix de la période, les avertissements et la source affichée."""
    if demo:
        prices = load_prices(SAMPLE)
        start = prices.index[-1] - pd.DateOffset(months=months)
        return prices[prices.index >= start], [], "Données fictives (jeu d'exemple)"
    prices, warnings = get_prices(months)
    return prices, warnings, "Yahoo Finance (clôtures quotidiennes)"


def render(months: int, demo: bool) -> list:
    """Calcule et affiche la période choisie, ou un message d'erreur clair."""
    try:
        prices, warnings, source = load_data(months, demo)
        metrics = calculate_metrics(prices)
    except (DataError, ValueError) as error:
        return build_error(str(error))
    return build_results(prices, metrics, source, warnings, demo)


def create_app(demo: bool = False) -> Dash:
    """Crée l'application : sélecteur de période et zone de résultats."""
    app = Dash(__name__, title="MarketPulse")
    app.layout = html.Div(
        [
            html.H1(
                "MarketPulse : BNP Paribas et Société Générale face au CAC 40",
                style={"fontSize": "26px", "marginBottom": "4px"},
            ),
            html.Div(
                [
                    html.Span("Période : ", style={"fontWeight": "600"}),
                    dcc.RadioItems(
                        id="period",
                        options=[{"label": f"{m} mois", "value": m} for m in PERIODS],
                        value=DEFAULT_PERIOD,
                        inline=True,
                        inputStyle={"marginLeft": "12px", "marginRight": "4px"},
                    ),
                ],
                style={"display": "flex", "alignItems": "center", "margin": "12px 0"},
            ),
            html.Div(render(DEFAULT_PERIOD, demo), id="results"),
        ],
        style=PAGE,
    )

    # Quand on change de période, tout le contenu est recalculé et remplacé.
    @app.callback(
        Output("results", "children"),
        Input("period", "value"),
        prevent_initial_call=True,
    )
    def update(months):
        return render(months, demo)

    return app


def main() -> None:
    parser = argparse.ArgumentParser(description="Dashboard MarketPulse")
    parser.add_argument(
        "--demo", action="store_true", help="utiliser les données fictives"
    )
    args = parser.parse_args()
    create_app(demo=args.demo).run(debug=False)


if __name__ == "__main__":
    main()
