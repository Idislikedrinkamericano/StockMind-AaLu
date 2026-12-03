"""Pure Plotly builders over validated current-run data; no I/O or calculations."""
from __future__ import annotations

from html import escape

import plotly.graph_objects as go
from plotly.subplots import make_subplots

from app.ui.chart_data import ChartWindow
from app.ui import chart_theme as theme


def _dates(view: ChartWindow) -> list[str]:
    return [b.date for b in view.bars]


def _line(view, name, label, color, *, dash="solid", percent=False):
    values = list(view.values(name))
    return go.Scatter(x=_dates(view), y=values, name=label, mode="lines+markers" if len(values) == 1 else "lines",
                      connectgaps=False, line=dict(color=color, width=2, dash=dash),
                      hovertemplate="%{x}<br>" + label + (": %{y:.2%}" if percent else ": %{y:.3f}") + "<extra></extra>")


def market_figure(view: ChartWindow, *, compact: bool = False) -> go.Figure | None:
    if not view.bars:
        return None
    history = view.history
    volume = not compact and any(b.volume is not None for b in view.bars)
    rows = 2 if volume else 1
    fig = make_subplots(rows=rows, cols=1, shared_xaxes=True, vertical_spacing=0.06,
                        row_heights=[0.75, 0.25] if volume else [1])
    if history.has_ohlc and not compact:
        fig.add_trace(go.Candlestick(
            x=_dates(view), open=[b.open for b in view.bars], high=[b.high for b in view.bars],
            low=[b.low for b in view.bars], close=[b.close for b in view.bars], name="Observed OHLC",
            increasing_line_color=theme.POSITIVE, decreasing_line_color=theme.NEGATIVE,
            text=[f"{b.date}<br>Open {b.open:,.4f}<br>High {b.high:,.4f}<br>Low {b.low:,.4f}<br>Close {b.close:,.4f}"
                  for b in view.bars], hoverinfo="text"), row=1, col=1)
    else:
        fig.add_trace(go.Scatter(x=_dates(view), y=[b.close for b in view.bars], name="Observed Close",
                                mode="lines+markers" if len(view.bars) == 1 else "lines", connectgaps=False,
                                line=dict(color=theme.ACCENT, width=2),
                                hovertemplate="%{x}<br>Close: %{y:,.4f}<extra></extra>"), row=1, col=1)
    if not compact and any(v is not None for v in view.values("ma20")):
        fig.add_trace(_line(view, "ma20", "MA20 · computed", theme.WARNING, dash="dash"), row=1, col=1)
    if volume:
        fig.add_trace(go.Bar(x=_dates(view), y=[b.volume for b in view.bars], name="Observed volume",
                             marker_color=theme.INFORMATION,
                             hovertemplate="%{x}<br>Volume: %{y:,.0f}<extra></extra>"), row=2, col=1)
        fig.update_yaxes(title_text="Volume · " + escape(history.volume_unit or "unit unknown"), row=2, col=1)
    fig.update_yaxes(title_text="Price · " + escape(history.currency or "currency unknown"), row=1, col=1)
    fig.update_xaxes(rangeslider_visible=False)
    fig.update_xaxes(title_text="Observation date", row=rows, col=1)
    return theme.apply_theme(fig, history, "Price overview" if compact else "Observed price & volume",
                             height=250 if compact else 460 if volume else 360, display_range=view.label)


def rsi_figure(view: ChartWindow) -> go.Figure | None:
    if not any(v is not None for v in view.values("rsi14")):
        return None
    fig = go.Figure(_line(view, "rsi14", "Wilder RSI14 · computed", theme.ACCENT))
    for value in (30, 70):
        fig.add_hline(y=value, line_dash="dot", line_color=theme.SECONDARY,
                      annotation_text=f"Reference {value}", annotation_font_color=theme.SECONDARY)
    fig.update_yaxes(title_text="RSI · 0–100", range=[0, 100])
    return theme.apply_theme(fig, view.history, "RSI · reference levels, not trade signals", display_range=view.label)


def macd_figure(view: ChartWindow) -> go.Figure | None:
    if not any(v is not None for v in view.values("macd")):
        return None
    fig = go.Figure()
    values = list(view.values("histogram"))
    fig.add_trace(go.Bar(x=_dates(view), y=values, name="MACD − signal",
                         marker_color=[theme.POSITIVE if v is not None and v >= 0 else theme.NEGATIVE for v in values],
                         hovertemplate="%{x}<br>Histogram: %{y:.4f}<extra></extra>"))
    fig.add_trace(_line(view, "macd", "MACD 12/26", theme.INFORMATION))
    fig.add_trace(_line(view, "signal", "Signal EMA9", theme.WARNING, dash="dash"))
    fig.update_yaxes(title_text="Price units · " + escape(view.history.currency or "currency unknown"))
    return theme.apply_theme(fig, view.history, "MACD · computed from observed history", display_range=view.label)


def return_figure(view: ChartWindow) -> go.Figure | None:
    if not any(v is not None for v in view.values("price_return")):
        return None
    fig = go.Figure(_line(view, "price_return", "Price return · computed", theme.INFORMATION, percent=True))
    fig.update_yaxes(title_text="Price return", tickformat=".0%")
    return theme.apply_theme(fig, view.history, f"Price return · base {view.history.bars[0].date}", display_range=view.label)


def drawdown_figure(view: ChartWindow) -> go.Figure | None:
    if not any(v is not None for v in view.values("drawdown")):
        return None
    line = _line(view, "drawdown", "Drawdown · negative fraction", theme.NEGATIVE, percent=True)
    line.update(fill="tozeroy", fillcolor="rgba(248,113,113,0.12)")
    fig = go.Figure(line)
    fig.update_yaxes(title_text="Drawdown", tickformat=".0%", rangemode="tozero")
    return theme.apply_theme(fig, view.history, "Historical drawdown · computed", display_range=view.label)
