from pathlib import Path

import pytest

from src.analytics.metrics import calculate_metrics
from src.app.dashboard import make_figure, make_kpis
from src.app.main import create_app
from src.data.data_format import load_prices

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def sample():
    prices = load_prices(FIXTURES / "complete.csv")
    return prices, calculate_metrics(prices)


def test_figure_has_three_curves_with_dashed_index(sample):
    prices, metrics = sample
    figure = make_figure(prices, metrics)

    assert [trace.name for trace in figure.data] == [
        "BNP Paribas",
        "Société Générale",
        "CAC 40",
    ]
    assert figure.data[2].line.dash == "dash"
    assert [trace.y[-1] for trace in figure.data] == pytest.approx([110, 95, 102])


def test_kpis_match_scope_example(sample):
    _, metrics = sample
    texts = [str(card.children) for card in make_kpis(metrics)]

    assert "+10.00 %" in texts[0] and "+8.00 points" in texts[0]
    assert "-5.00 %" in texts[1] and "-7.00 points" in texts[1]
    assert "+2.00 %" in texts[2]


def test_app_starts_with_sample_data():
    app = create_app()

    assert "Données fictives" in str(app.layout)


def test_first_return_is_a_dash_not_nan(sample):
    prices, metrics = sample
    figure = make_figure(prices, metrics)

    # Le premier rendement n'existe pas : on affiche un tiret, pas « NaN ».
    assert all(trace.customdata[0][1] == "—" for trace in figure.data)
    assert figure.data[0].customdata[1][1] == "+2.00 %"
