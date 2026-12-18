"""Display report/chart bases without certifying unretained tool input histories.

Pure presentation over this result's sanitized observations. No fetch, formula
replacement, report mutation or inference of missing dates/currency/adjustment.
"""
from __future__ import annotations

import math

from app.ui import formatting as f
from app.ui.chart_data import ChartHistory
from app.tools.provenance import FINGERPRINT_VERSION, history_fingerprint
from app.ui.trace_adapter import linked_input


def _source(result, tool):
    return next((item for item in result.sources if item.get("tool") == tool), {})


def metric_basis(result, tool: str) -> str:
    """Compact request metadata, not a claim about actual acquired coverage."""
    source = _source(result, tool)
    inputs = source.get("inputs") or {}
    return f"Report request: {inputs.get('period') or source.get('period') or 'unknown'} · Source: {source.get('source') or 'unavailable'}"


def comparison_rows(result, history: ChartHistory | None) -> list[dict]:
    if history is not None and not history.belongs_to(result.symbol, result.mode, result.run_id):
        history = None
    usable = history is not None and bool(history.bars)
    km = (result.report or {}).get("key_metrics") or {}
    technical = result.technical
    ma = (technical.get("calculate_ma") or {}).get("value")
    macd = (technical.get("calculate_macd") or {}).get("value") or {}
    dd = (technical.get("calculate_drawdown") or {}).get("value") or {}
    macd = macd if isinstance(macd, dict) else {}
    dd = dd if isinstance(dd, dict) else {}

    def last(key):
        seq = history.series.get(key, ()) if usable else ()
        return seq[-1] if seq else None

    drawdowns = history.series.get("drawdown", ()) if usable else ()
    chart_max = -min(drawdowns) if drawdowns and all(f.finite_number(v) for v in drawdowns) else None
    chart_current = -last("drawdown") if f.finite_number(last("drawdown")) else None
    specs = [
        ("Available price / last Close", "get_stock_price", km.get("price"), history.bars[-1].close if usable else None, "price"),
        ("Historical price return", "get_historical_prices", km.get("change"), last("price_return"), "return"),
        ("RSI14", "calculate_rsi", km.get("rsi"), last("rsi14"), "rsi"),
        ("MA20", "calculate_ma", ma, last("ma20"), "ma"),
        ("MACD", "calculate_macd", macd.get("macd"), last("macd"), "macd"),
        ("MACD signal", "calculate_macd", macd.get("signal"), last("signal"), "macd"),
        ("MACD histogram", "calculate_macd", macd.get("histogram"), last("histogram"), "macd"),
        ("Maximum drawdown magnitude", "calculate_drawdown", km.get("max_drawdown"), chart_max, "drawdown"),
        ("Current drawdown magnitude", "calculate_drawdown", dd.get("current_drawdown"), chart_current, "drawdown"),
        ("Annualized volatility", "calculate_volatility", km.get("annualized_volatility"), None, "volatility"),
    ]
    chart_basis = (f"{history.requested_period or 'unknown'} requested · {history.source or 'unavailable'} · "
                   f"{history.observation_ref or 'unavailable'} · {history.bars[0].date} to {history.bars[-1].date} · "
                   f"{len(history.bars)} bars · {history.frequency or 'unknown'} · Close"
                   if usable else "Unavailable: no bound, validated history")
    rows = []
    for label, tool, value, chart, kind in specs:
        source = _source(result, tool)
        inputs = source.get("inputs") or {}
        period = inputs.get("period") or source.get("period")
        ref = source.get("observation_ref")
        provenance = linked_input(result, source)
        same_ref = usable and bool(ref) and ref == history.observation_ref
        basis = metric_basis(result, tool) + f" · {ref or 'observation reference unavailable'}"
        if kind == "price":
            basis += f" · {source.get('data_period') or 'price type unknown'} · market as-of: {source.get('as_of') or 'unavailable'}"
        elif kind == "return" and same_ref:
            basis += f" · {history.bars[0].date} to {history.bars[-1].date} · {len(history.bars)} bars · Close price return"
        elif provenance:
            basis += (f" · {provenance.get('observed_start') or 'unknown'} to {provenance.get('observed_end') or 'unknown'}"
                      f" · {provenance.get('bar_count')} bars · calculation inputs: {provenance.get('input_count')} Close values")
        else:
            basis += " · actual dates / input history fingerprint unavailable (not retained)"
        if kind in {"ma", "rsi"}:
            basis += f" · indicator window: {inputs.get('window', 'unknown')} bars"
        if not usable or not f.finite_number(value) or not f.finite_number(chart):
            assessment = "Unavailable: missing report/chart value or bound history."
        elif not source.get("source") or not ref:
            assessment = "Unconfirmed: observation provenance unavailable."
        elif source["source"] not in {history.source, f"computed from {history.source} data"}:
            assessment = "Different sources; consistency unconfirmed."
        elif kind == "price":
            assessment = "Independent quote vs historical Close; same-time basis unconfirmed."
        elif not period or not history.requested_period:
            assessment = "Unconfirmed: requested period unavailable."
        elif kind in {"ma", "rsi"} and inputs.get("window") != {"ma": 20, "rsi": 14}[kind]:
            assessment = "Different or unknown indicator window; not comparable."
        elif (provenance and provenance.get("fingerprint_algorithm") == FINGERPRINT_VERSION
              and provenance.get("input_scope") == "ordered-date-close-calculation-input"
              and provenance.get("ticker") == history.symbol and provenance.get("source") == history.source
              and provenance.get("frequency") == history.frequency == "1d"
              and provenance.get("requested_period") == period
              and provenance.get("calculation") == {"ma": "moving_average", "rsi": "rsi", "macd": "macd", "drawdown": "drawdown"}.get(kind)
              and provenance.get("parameters") == {"ma": {"window": 20}, "rsi": {"window": 14, "smoothing": "Wilder"},
                  "macd": {"fast": 12, "slow": 26, "signal": 9, "initialization": "first-price EMA"},
                  "drawdown": {"peak": "running Close maximum"}}.get(kind)
              and provenance.get("input_count") == (20 if kind == "ma" else len(history.bars))
              and provenance.get("input_sha256") == history_fingerprint(history.bars[-20:] if kind == "ma" else history.bars, close_only=True)):
            tolerance = 5.00001e-7 if kind in {"macd", "drawdown"} else 1e-12
            equal = math.isclose(value, chart, rel_tol=1e-12, abs_tol=tolerance)
            assessment = ("Consistent: recorded Close calculation input fingerprints match." if equal else
                          "Mismatch despite matching recorded Close calculation inputs.")
            if period != history.requested_period:
                assessment += " Full requested windows differ."
        elif period != history.requested_period:
            assessment = "Different requested windows; values are not required to match."
        elif kind != "return" and history.frequency != "1d":
            assessment = "Different or unknown frequency; scalar tools request daily history."
        else:
            # MACD and drawdown tools round to six decimals; returns/RSI/MA do not.
            tolerance = 5.00001e-7 if kind in {"macd", "drawdown"} else 1e-12
            equal = math.isclose(value, chart, rel_tol=1e-12, abs_tol=tolerance)
            if kind == "return" and same_ref:
                assessment = "Consistent: same retained observation." if equal else "Mismatch on the same retained observation."
            elif kind == "return":
                assessment = "Different history observations; consistency unconfirmed."
            else:
                assessment = ("Values agree within rounding" if equal else "Values differ") + "; same input history unconfirmed (not retained)."
        def formatter(v):
            if kind in {"return", "drawdown", "volatility"}:
                return f.number(v * 100, 4) + "%" if f.finite_number(v) and f.finite_number(v * 100) else "N/A"
            return f.number(v, 6)
        rows.append(dict(metric=label, report_value=formatter(value), chart_value=formatter(chart),
                         report_basis=basis, chart_basis=chart_basis, assessment=assessment))
    return rows
