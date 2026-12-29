"""Point d'entrée du dashboard : python -m src.app.main (via scripts/run.sh)."""

from pathlib import Path

from dash import Dash

from src.analytics.metrics import calculate_metrics
from src.app.dashboard import build_layout
from src.data.data_format import load_prices

SAMPLE = Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "complete.csv"


def create_app() -> Dash:
    """Crée l'application Dash avec les données d'exemple."""
    prices = load_prices(SAMPLE)
    metrics = calculate_metrics(prices)
    app = Dash(__name__, title="MarketPulse")
    app.layout = build_layout(
        prices, metrics, source="Données fictives (jeu d'exemple)", warnings=[]
    )
    return app


if __name__ == "__main__":
    create_app().run(debug=False)
