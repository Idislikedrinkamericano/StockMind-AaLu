"""Streamlit chart presentation; interactions never execute research or fetch data."""
from __future__ import annotations

import streamlit as st

from app.ui import charts, components
from app.ui.consistency import comparison_rows
from app.ui.chart_data import ChartHistory, ChartWindow, range_options, select_window
from app.ui.chart_theme import PLOT_CONFIG


def current_history(result) -> ChartHistory | None:
    history = result.history
    if history is not None and history.belongs_to(result.symbol, result.mode, result.run_id):
        return history
    return None


def controls(history: ChartHistory | None) -> ChartWindow | None:
    if history is None or not history.bars:
        return None
    st.markdown("#### Historical chart range")
    label = st.radio("Display existing observations", range_options(history), horizontal=True, key="chart_range")
    view = select_window(history, label)
    st.caption(view.notice + f" Actual display: {view.bars[0].date} to {view.bars[-1].date} · {len(view.bars)} bars. No new requests.")
    return view


def provenance_caption(view: ChartWindow):
    h = view.history
    prefix = "Demo research · Synthetic data · Not live market data" if h.mode == "Demo" else "Real research · observed history, not a live quote"
    # Text widget, not unsafe HTML/Markdown interpolation of source metadata.
    st.text(f"{prefix}\n{h.symbol} · Source: {h.source} · {view.bars[0].date} to {view.bars[-1].date}\n"
            f"Frequency: {h.frequency or 'unknown'} · Currency: {h.currency or 'unknown'} · Adjustment: {h.adjustment_basis or 'unknown'}")


def display(builder, view, *, name, missing, **options):
    if view is None:
        st.info("Historical data unavailable for this chart. See Sources & Evidence for the current-run reason.")
        return
    try:
        figure = builder(view, **options)
        if figure is None:
            st.info(missing)
            return
        st.plotly_chart(figure, width="stretch", theme=None, on_select="ignore", config=PLOT_CONFIG,
                        key=f"chart_{view.history.run_id}_{name}",
                        alt=f"{view.history.symbol} {name}, {view.bars[0].date} to {view.bars[-1].date}. Source: {view.history.source}. {view.history.mode} research.")
        provenance_caption(view)
    except (ValueError, TypeError, OverflowError):
        # A single malformed figure cannot hide other results or expose raw data/errors.
        st.warning("This chart could not be displayed. Existing report values remain available.")


def market(view):
    display(charts.market_figure, view, name="market", missing="Historical price data unavailable.")
    if view is not None:
        if not any(b.volume is not None for b in view.bars):
            st.info("Volume unavailable in this display range; missing values are not zero.")
        if not any(v is not None for v in view.values("ma20")):
            st.info("MA20 unavailable: insufficient valid history or numerical range exceeded.")
        st.caption("MA20 is a 20-bar simple average computed from observed history, before display filtering. Calendar gaps are left unfilled.")


def technical(view):
    display(charts.rsi_figure, view, name="rsi", missing="RSI history unavailable: requires 15 valid closes within numerical limits.")
    display(charts.macd_figure, view, name="macd", missing="MACD history unavailable: requires 35 valid closes within numerical limits.")
    display(charts.return_figure, view, name="returns", missing="Price return unavailable: requires at least two valid closes within numerical limits.")
    st.caption("Computed from observed history: Wilder RSI14; MACD 12/26/9 with first-price EMA initialization and 34-bar warm-up. Reference levels are not trade signals.")
    st.caption("Price return = close / first observed close − 1. The base date does not change with display range. This is not a verified dividend-inclusive total return.")
    st.caption("Charts may use a different history window from individual tool metrics below; they do not replace or recalibrate the report.")


def risk(view, result):
    display(charts.drawdown_figure, view, name="drawdown", missing="Drawdown history unavailable: requires at least two valid closes within numerical limits.")
    st.caption("Drawdown = (close − running historical peak) / peak. The curve is negative; report drawdown magnitudes are positive. Peaks retain the full acquired-history basis. Historical risk is not a future guarantee.")
    rows = comparison_rows(result, view.history if view is not None else None)
    st.markdown("#### Report metric basis vs chart calculation basis")
    st.markdown(components.table(["Metric (positive magnitude)", "Report / tool", "Chart full history", "Comparison"],
        [(r["metric"], r["report_value"], r["chart_value"], r["assessment"]) for r in rows if "drawdown" in r["metric"]],
        caption="Chart magnitudes use the full acquired history, not only the cropped display. The plotted curve remains negative."), unsafe_allow_html=True)
    dd = next(r for r in rows if r["metric"] == "Maximum drawdown magnitude")
    st.text("Report metric basis: " + dd["report_basis"] + "\nChart calculation basis: " + dd["chart_basis"])
    st.caption("Rolling volatility unavailable: this release preserves the observed annualized metric only.")


def evidence(history):
    st.markdown("#### Chart data provenance")
    if history is None:
        st.info("Historical data unavailable or not bound to this research result.")
        return
    if history.reason:
        st.info(history.reason)
    for warning in history.warnings:
        st.warning(warning)
    p = history.provenance()
    rows = [(label, p[key]) for label, key in (
        ("Source", "source"), ("Observation reference", "observation_ref"), ("Research run", "run_id"),
        ("Mode", "mode"), ("Requested period", "requested_period"), ("Frequency", "frequency"),
        ("Observed start", "observed_start"), ("Observed end", "observed_end"), ("Bars", "bar_count"),
        ("Currency", "currency"), ("Adjustment basis", "adjustment_basis"), ("Volume unit", "volume_unit"),
        ("Retrieved at", "retrieved_at"), ("Source note", "source_note"),
        ("Normalized history SHA-256", "history_sha256"), ("Date / Close SHA-256", "close_sha256"))]
    st.markdown(components.table(["Chart input", "Observed metadata"], rows,
                                caption="One history observation per run. Unknown metadata is not inferred from quotes or financial statements."), unsafe_allow_html=True)
    with st.expander("Chart provenance · structured metadata"):
        st.json(p)


def consistency(result, history):
    with st.expander("Report & chart metric bases"):
        rows = comparison_rows(result, history)
        st.markdown(components.table(
            ["Metric", "Report / tool", "Chart full history", "Report metric basis", "Chart calculation basis", "Comparison"],
            [(r["metric"], r["report_value"], r["chart_value"], r["report_basis"], r["chart_basis"], r["assessment"]) for r in rows],
            caption="Full-history values are independent of the chart display filter. Equal numbers or matching request periods do not prove identical input snapshots."), unsafe_allow_html=True)
        st.caption("New scalar observations retain actual input metadata and scoped fingerprints, not full input bars. Complete execution-linked provenance can confirm matching Close inputs; legacy or incomplete links stay unconfirmed. Retrieval timestamps are not market as-of times. Close-based return is not verified total return. MA20 uses the last 20 closes; RSI14 uses Wilder smoothing; MACD uses 12/26/9, first-price EMA initialization and 34-bar warm-up. MACD/drawdown comparisons allow six-decimal tool rounding.")
