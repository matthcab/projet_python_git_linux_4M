"""Page Dash de MarketPulse (T7) : trois courbes en base 100 et indicateurs."""

import pandas as pd
import plotly.graph_objects as go
from dash import dcc, html

from src.analytics.metrics import Metrics

# Nom affiché, unité du cours et couleur de chaque ticker.
NAMES = {"BNP.PA": "BNP Paribas", "GLE.PA": "Société Générale", "^FCHI": "CAC 40"}
UNITS = {"BNP.PA": "€", "GLE.PA": "€", "^FCHI": "points"}
COLORS = {"BNP.PA": "#00915A", "GLE.PA": "#E2001A", "^FCHI": "#6B7280"}
INDEX = "^FCHI"

# Styles de la page, gardés ici pour rester simples.
FONT = "-apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
PAGE = {"fontFamily": FONT, "maxWidth": "1100px", "margin": "0 auto", "padding": "24px"}
CONTEXT = {"color": "#6B7280", "fontSize": "14px", "marginTop": "0"}
WARNING = {
    "background": "#FEF3C7",
    "color": "#92400E",
    "padding": "8px 12px",
    "borderRadius": "6px",
}
DEMO = {
    "background": "#DBEAFE",
    "color": "#1E40AF",
    "padding": "8px 12px",
    "borderRadius": "6px",
    "fontWeight": "600",
}
ERROR = {
    "background": "#FEE2E2",
    "color": "#991B1B",
    "padding": "16px",
    "borderRadius": "8px",
}
KPI_ROW = {"display": "flex", "gap": "16px", "margin": "24px 0"}
CARD = {
    "flex": "1",
    "padding": "16px",
    "borderRadius": "10px",
    "background": "#F9FAFB",
    "boxShadow": "0 1px 3px rgba(0, 0, 0, 0.12)",
}


def make_figure(prices: pd.DataFrame, metrics: Metrics) -> go.Figure:
    """Graphique base 100 des trois séries, l'indice en pointillés."""
    figure = go.Figure()
    for ticker, name in NAMES.items():
        # Au survol : cours (ou niveau) et rendement depuis la séance précédente.
        # Le premier rendement n'existe pas : on affiche un tiret à la place.
        hover_data = [
            [
                f"{price:.2f} {UNITS[ticker]}",
                "—" if pd.isna(ret) else f"{ret:+.2f} %",
            ]
            for price, ret in zip(prices[ticker], metrics.returns_pct[ticker])
        ]
        figure.add_trace(
            go.Scatter(
                x=metrics.base100.index,
                y=metrics.base100[ticker],
                name=name,
                mode="lines",
                line={
                    "color": COLORS[ticker],
                    "width": 2,
                    "dash": "dash" if ticker == INDEX else "solid",
                },
                customdata=hover_data,
                hovertemplate=(
                    "Cours : %{customdata[0]}<br>"
                    "Rendement depuis la séance précédente : %{customdata[1]}<br>"
                    "Base 100 : %{y:.2f}"
                    f"<extra>{name}</extra>"
                ),
            )
        )
    figure.add_hline(y=100, line={"color": "#D1D5DB", "width": 1})
    figure.update_layout(
        template="plotly_white",
        title="Performance comparée en base 100",
        yaxis_title="Base 100 (100 = première date de la période)",
        hovermode="x unified",
        legend={"orientation": "h", "y": -0.15},
        margin={"l": 60, "r": 50, "t": 60, "b": 40},
    )
    # Dates sans heures, et sans les week-ends (pas de séance). Sur une période
    # très courte, on affiche une étiquette par séance, la dernière comprise.
    short = len(prices) < 15
    figure.update_xaxes(
        tickformat="%d/%m/%Y",
        hoverformat="%d/%m/%Y",
        rangebreaks=[{"bounds": ["sat", "mon"]}],
        tickvals=list(prices.index) if short else None,
        ticklabeloverflow="allow",
    )
    return figure


def make_kpis(metrics: Metrics) -> list[html.Div]:
    """Performance cumulée de chaque série et écart des banques au CAC 40."""
    last_perf = metrics.cumulative_pct.iloc[-1]
    last_gap = metrics.relative_pp.iloc[-1]
    cards = []
    for ticker, name in NAMES.items():
        perf = last_perf[ticker]
        lines = [
            html.Div(name, style={"color": "#6B7280", "fontSize": "14px"}),
            html.Div(
                f"{perf:+.2f} %",
                style={
                    "fontSize": "28px",
                    "fontWeight": "600",
                    "color": "#00915A" if perf >= 0 else "#E2001A",
                },
            ),
            html.Div("Performance sur la période", style={"fontSize": "12px"}),
        ]
        if ticker != INDEX:
            lines.append(
                html.Div(
                    f"Écart au CAC 40 : {last_gap[ticker]:+.2f} points",
                    style={"marginTop": "8px", "fontWeight": "500"},
                )
            )
        style = {**CARD, "borderTop": f"4px solid {COLORS[ticker]}"}
        cards.append(html.Div(lines, className="kpi", style=style))
    return cards


def build_results(
    prices: pd.DataFrame,
    metrics: Metrics,
    source: str,
    warnings: list[str],
    demo: bool = False,
) -> list:
    """Résultats de la période : contexte, avertissements, indicateurs, graphique."""
    start, end = prices.index[0], prices.index[-1]
    context = (
        f"Source : {source} · Fréquence : quotidienne · "
        f"Période : {start:%d/%m/%Y} → {end:%d/%m/%Y} ({len(prices)} séances) · "
        "Hors dividendes"
    )
    banner = [html.P("Mode démo : données fictives", id="demo", style=DEMO)]
    return [
        *(banner if demo else []),
        html.P(context, id="context", style=CONTEXT),
        html.Div([html.P(w, style=WARNING) for w in warnings], id="warnings"),
        html.Div(make_kpis(metrics), id="kpis", style=KPI_ROW),
        dcc.Graph(id="base100-chart", figure=make_figure(prices, metrics)),
    ]


def build_error(message: str) -> list:
    """Message d'erreur seul : aucun ancien chiffre ne reste affiché."""
    return [
        html.Div(
            [html.Strong("Impossible d'afficher les résultats. "), message],
            id="error",
            style=ERROR,
        )
    ]
