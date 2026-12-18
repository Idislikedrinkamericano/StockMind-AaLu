"""Offline audit of actual Demo tool inputs and conservative UI basis disclosure."""
import copy
import json
import socket
from collections import Counter
from contextvars import ContextVar
from dataclasses import replace
from datetime import datetime, timezone
from functools import wraps

import pytest

from app.graph.workflow import _grounded_or_no_data_report
from app.tools import analysis
from app.tools import providers
from app.ui import adapter
from app.ui.chart_data import HistoryBar, derive_series, extract_history, history_fingerprint, select_window
from app.ui.consistency import comparison_rows, metric_basis
from tests.test_chart_data import history_observation
from tests.test_ui_adapter import state_for


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("Consistency tests must not contact a network or real factory")
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    for module in (adapter, __import__('app.agents.react_agent', fromlist=['get_chat_model'])):
        monkeypatch.setattr(module, "get_chat_model", forbidden)
        monkeypatch.setattr(module, "get_data_provider", forbidden)
    class FixedDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 11, 30, 12, tzinfo=timezone.utc).astimezone(tz)
    monkeypatch.setattr(providers, "datetime", FixedDateTime)


@pytest.fixture
def demo(monkeypatch):
    # Instrument only the test boundary; execute the normal Agent, tools,
    # provider, validation and deterministic report without changing values.
    current_tool = ContextVar("audit_tool", default="unavailable")
    calls, states = [], []
    get_history = providers.MockMarketDataProvider.get_historical_prices
    build_tools = adapter.build_tools
    run = adapter.StockMindAgent.run
    def recorded(self, ticker, period, interval):
        history = get_history(self, ticker, period, interval)
        bars = tuple(HistoryBar(**b.model_dump(mode="json")) for b in history.bars)
        calls.append(dict(tool=current_tool.get(), ticker=ticker, period=period,
                          interval=interval, source=history.source, bars=bars,
                          fingerprint=history_fingerprint(bars),
                          close_fingerprint=history_fingerprint(bars, close_only=True)))
        return history
    def wrapped_tools(provider):
        tools = build_tools(provider)
        for tool in tools:
            @wraps(tool.func)
            def wrapped(*args, _func=tool.func, _name=tool.name, **kwargs):
                token = current_tool.set(_name)
                try:
                    return _func(*args, **kwargs)
                finally:
                    current_tool.reset(token)
            tool.func = wrapped
        return tools
    def recorded_run(self, *args, **kwargs):
        state = run(self, *args, **kwargs)
        states.append(state)
        return state
    monkeypatch.setattr(providers.MockMarketDataProvider, "get_historical_prices", recorded)
    monkeypatch.setattr(adapter, "build_tools", wrapped_tools)
    monkeypatch.setattr(adapter.StockMindAgent, "run", recorded_run)
    result = adapter.run_analysis(adapter.ResearchRequest("AAPL"))
    assert result.agent_status == "finished" and result.status == "partial"
    return result, calls, states[0]


def test_same_period_demo_requests_are_identical_and_sources_are_original_indices(demo):
    result, calls, state = demo
    assert Counter(c["period"] for c in calls) == {"6mo": 3, "3mo": 1, "1y": 2}
    for period in ("6mo", "1y"):
        selected = [c for c in calls if c["period"] == period]
        assert len({c["fingerprint"] for c in selected}) == 1
        assert len({c["close_fingerprint"] for c in selected}) == 1
    assert all(c["source"] == "mock" and c["ticker"] == "AAPL" and c["interval"] == "1d" for c in calls)
    direct = next(c for c in calls if c["tool"] == "get_historical_prices")
    assert result.history.bars == direct["bars"]
    assert result.history.fingerprint == direct["fingerprint"]
    assert result.history.close_fingerprint == direct["close_fingerprint"]
    for i, obs in enumerate(state["observations"]):
        source = next(s for s in result.sources if s["tool"] == obs["tool"])
        assert source["observation_ref"] == f"observations[{i}]:{obs['tool']}"
    assert result.history.currency is None and result.history.adjustment_basis is None
    assert result.history.volume_unit is None  # USD quote does not supply history units.


@pytest.mark.parametrize("metric", ["max_drawdown", "current_drawdown", "return", "rsi", "ma", "macd", "signal", "histogram", "volatility"])
def test_actual_tool_results_match_series_on_their_own_recorded_input(demo, metric):
    result, calls, _ = demo
    tool = {"max_drawdown": "calculate_drawdown", "current_drawdown": "calculate_drawdown",
            "return": "get_historical_prices", "rsi": "calculate_rsi", "ma": "calculate_ma",
            "macd": "calculate_macd", "signal": "calculate_macd", "histogram": "calculate_macd",
            "volatility": "calculate_volatility"}[metric]
    call = next(c for c in calls if c["tool"] == tool)
    series, warnings = derive_series(call["bars"])
    assert not warnings
    km = result.report["key_metrics"]
    if metric in {"max_drawdown", "current_drawdown"}:
        actual = km[metric] if metric == "max_drawdown" else result.technical[tool]["value"][metric]
        assert actual == result.technical[tool]["value"][metric]
        expected = -min(series["drawdown"]) if metric == "max_drawdown" else -series["drawdown"][-1]
        assert actual == pytest.approx(expected, abs=5e-7, rel=0)
    elif metric == "volatility":
        assert km["annualized_volatility"] == analysis.compute_annualized_volatility([b.close for b in call["bars"]])
    else:
        expected = series[{"return": "price_return", "rsi": "rsi14", "ma": "ma20"}.get(metric, metric)][-1]
        actual = (km["change"] if metric == "return" else km["rsi"] if metric == "rsi" else
                  result.technical[tool]["value"] if metric == "ma" else result.technical[tool]["value"][metric])
        assert actual == pytest.approx(expected, abs=5e-7 if tool == "calculate_macd" else 1e-12, rel=0)


def test_different_windows_explain_drawdown_but_do_not_rewrite_report(demo):
    result, calls, _ = demo
    original = copy.deepcopy(result.report)
    by_tool = {c["tool"]: c for c in calls}
    risk = by_tool["calculate_drawdown"]
    assert len(risk["bars"]) == 365 and len(result.history.bars) == 180
    assert risk["fingerprint"] != result.history.fingerprint
    assert [b.close for b in risk["bars"][-180:]] == [b.close for b in result.history.bars]
    assert result.report["key_metrics"]["max_drawdown"] != pytest.approx(-min(result.history.series["drawdown"]), abs=5e-7)
    # Latest MA20 inputs match even though the requested full windows differ.
    assert [b.close for b in by_tool["calculate_ma"]["bars"][-20:]] == [b.close for b in result.history.bars[-20:]]
    rows = {r["metric"]: r for r in comparison_rows(result, result.history)}
    for metric in ("Maximum drawdown magnitude", "Current drawdown magnitude"):
        assert "Different requested windows" in rows[metric]["assessment"]
    assert "1y" in rows["Maximum drawdown magnitude"]["report_basis"]
    assert "365 bars" in rows["Maximum drawdown magnitude"]["report_basis"]
    assert "Full requested windows differ" in rows["MA20"]["assessment"]
    assert "fingerprints match" in rows["MA20"]["assessment"]
    assert "6mo" in rows["Maximum drawdown magnitude"]["chart_basis"]
    assert "2026-06-04 to 2026-11-30" in rows["Maximum drawdown magnitude"]["chart_basis"]
    assert rows["Historical price return"]["assessment"] == "Consistent: same retained observation."
    for metric in ("RSI14", "MACD", "MACD signal", "MACD histogram"):
        assert "recorded Close calculation input fingerprints match" in rows[metric]["assessment"]
        # Confirmation now requires execution-linked actual input fingerprints, not just equal values.
    assert "Independent quote" in rows["Available price / last Close"]["assessment"]
    assert "as-of: unavailable" in rows["Available price / last Close"]["report_basis"]
    assert rows["Annualized volatility"]["chart_value"] == "N/A"
    for label in ("All Available", "1M", "3M", "6M"):
        view = select_window(result.history, label)
        assert comparison_rows(result, view.history) == list(rows.values())
        assert view.values("price_return") == result.history.series["price_return"][view.start:]
        assert view.values("drawdown") == result.history.series["drawdown"][view.start:]
    assert result.report == original


def test_mock_sequence_does_not_depend_on_call_order():
    provider = providers.MockMarketDataProvider()
    def bars(ticker, period):
        return provider.get_historical_prices(ticker, period, "1d").model_dump(mode="json")["bars"]
    first = bars("AAPL", "6mo")
    assert bars("MSFT", "6mo") != first
    assert len(bars("AAPL", "1y")) == 365
    assert bars("AAPL", "6mo") == first
    # Different periods can have different OHLC/volume on overlapping dates;
    # only closes align by Mock construction. Do not merge those observations.
    other = bars("AAPL", "3mo")
    assert [b["close"] for b in other] == [b["close"] for b in first[-90:]]
    assert other != first[-90:]


@pytest.mark.parametrize("field", ["source", "observation_ref", "period"])
def test_missing_metric_provenance_is_unconfirmed_not_inferred(demo, field):
    result, _, _ = demo
    source = next(s for s in result.sources if s["tool"] == "calculate_rsi")
    (source["inputs"] if field == "period" else source).pop(field)
    row = next(r for r in comparison_rows(result, result.history) if r["metric"] == "RSI14")
    assert "Unconfirmed" in row["assessment"] and "unavailable" in row["assessment"]


@pytest.mark.parametrize("change,expected", [
    ({"symbol": "MSFT"}, "Unavailable"), ({"mode": "Real"}, "Unavailable"),
    ({"run_id": "previous-run"}, "Unavailable"), ({"source": "yfinance"}, "Different sources"),
    ({"frequency": "1wk"}, "Different or unknown frequency"),
])
def test_mismatched_chart_identity_source_or_frequency_is_not_compared(demo, change, expected):
    result, _, _ = demo
    history = replace(result.history, **change)
    row = next(r for r in comparison_rows(result, history) if r["metric"] == "RSI14")
    assert expected in row["assessment"]


@pytest.mark.parametrize("tool,metric", [("calculate_ma", "MA20"), ("calculate_rsi", "RSI14")])
def test_nonmatching_indicator_window_is_not_called_consistent(demo, tool, metric):
    result, _, _ = demo
    next(s for s in result.sources if s["tool"] == tool)["inputs"]["window"] = 7
    row = next(r for r in comparison_rows(result, result.history) if r["metric"] == metric)
    assert "Different or unknown indicator window" in row["assessment"]


def test_distinct_history_observations_are_not_silently_substituted():
    state = state_for(price=None)
    first, second = history_observation(100), history_observation(80)
    state["observations"] = [first, second]
    state["final_output"] = _grounded_or_no_data_report(state, "AAPL")
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state, [])
    assert result.history.observation_ref == result.sources[0]["observation_ref"] == "observations[0]:get_historical_prices"
    assert len(result.history.bars) == 100
    other = extract_history([{}, second], symbol="AAPL", mode="Demo", provider="mock", run_id=result.run_id)
    rows = comparison_rows(result, other)
    assert "Different history observations" in next(r for r in rows if r["metric"] == "Historical price return")["assessment"]


def test_missing_values_and_history_remain_unavailable():
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state_for(price=None), [])
    rows = comparison_rows(result, result.history)
    assert all(r["report_value"] == r["chart_value"] == "N/A" for r in rows)
    assert all("Unavailable" in r["assessment"] for r in rows)
    assert "unknown" in metric_basis(result, "calculate_drawdown")


def test_same_observation_return_mismatch_is_not_hidden(demo):
    result, _, _ = demo
    result = copy.deepcopy(result)
    result.report["key_metrics"]["change"] += .1  # Adversarial display-boundary fixture only.
    row = next(r for r in comparison_rows(result, result.history) if r["metric"] == "Historical price return")
    assert row["assessment"] == "Mismatch on the same retained observation."


def test_fingerprint_is_stable_for_retrieval_times_but_sensitive_to_observed_values():
    obs = history_observation()
    def extract(item):
        return extract_history([item], symbol="AAPL", mode="Demo", provider="mock", run_id="audit")
    first = extract(obs)
    payload = json.loads(obs["result"])
    payload["timestamp"] = "2026-11-30T00:00:00Z"
    obs["result"] = json.dumps(payload)
    assert extract(obs).fingerprint == first.fingerprint
    payload["bars"][0]["volume"] += 1
    obs["result"] = json.dumps(payload)
    assert extract(obs).fingerprint != first.fingerprint
    assert extract(obs).close_fingerprint == first.close_fingerprint
    payload["bars"][0]["close"] += .01
    obs["result"] = json.dumps(payload)
    assert extract(obs).close_fingerprint != first.close_fingerprint
