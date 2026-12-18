"""Official AppTest checks chart lifecycle and requests; not browser visual QA."""
import json
import socket
from collections import Counter

import pytest

from app.graph.workflow import _grounded_or_no_data_report
from app.ui import adapter, charts
from app.ui.consistency import comparison_rows
from tests.test_chart_data import history_observation, modify
from tests.test_streamlit_ui import page, text, metrics
from tests.test_ui_adapter import state_for


@pytest.fixture(autouse=True)
def offline_page(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("P4-B2 page tests must not call a real provider, model or network")
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr("dotenv.load_dotenv", lambda *a, **kw: False)
    monkeypatch.setattr(adapter, "get_chat_model", forbidden)
    monkeypatch.setattr(adapter, "get_data_provider", forbidden)
    monkeypatch.setattr("app.agents.react_agent.get_chat_model", forbidden)
    monkeypatch.setattr("app.agents.react_agent.get_data_provider", forbidden)
    for name in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "STOCKMIND_LLM_PROVIDER", "STOCKMIND_LLM_MODEL",
                 "OPENAI_API_BASE", "OPENAI_BASE_URL", "ANTHROPIC_BASE_URL", "STOCKMIND_MAX_ITERATIONS",
                 "STOCKMIND_RUN_TIMEOUT_SECONDS", "STOCKMIND_LLM_TIMEOUT_SECONDS", "STOCKMIND_TOOL_TIMEOUT_SECONDS"):
        monkeypatch.delenv(name, raising=False)


def figures(app):
    return [json.loads(element.proto.spec) for element in app.get("plotly_chart")]


def mapped_result(request=None, obs=None, *, status="finished", errors=()):
    request = request or adapter.ResearchRequest("AAPL")
    state = state_for(ticker=request.symbol, status=status, errors=errors)
    if obs is not None:
        state["observations"].append(obs)
    state["final_output"] = _grounded_or_no_data_report(state, request.symbol)
    return adapter.map_state(request, state, [])


def test_initial_page_has_no_charts_and_real_without_key_is_blocked(monkeypatch):
    monkeypatch.setattr(adapter, "run_analysis", lambda *a, **k: pytest.fail("Not an authorized research request"))
    app = page()
    assert app.radio(key="mode").value == "Demo" and not figures(app)
    app.radio(key="mode").set_value("Real").run()
    assert not figures(app) and app.button[0].disabled and "OPENAI_API_KEY" in text(app)
    app.checkbox(key="confirmation").check().run()
    assert app.button[0].disabled and not figures(app)


def test_demo_graph_produces_charts_with_no_extra_requests_on_display_changes(monkeypatch):
    runs, histories = [], []
    agent_run = adapter.StockMindAgent.run
    history_call = adapter.MockMarketDataProvider.get_historical_prices
    def recorded_run(self, *args, **kwargs):
        runs.append(kwargs.get("ticker"))
        return agent_run(self, *args, **kwargs)
    def recorded_history(self, ticker, period, interval):
        histories.append((ticker, period, interval))
        return history_call(self, ticker, period, interval)
    monkeypatch.setattr(adapter.StockMindAgent, "run", recorded_run)
    monkeypatch.setattr(adapter.MockMarketDataProvider, "get_historical_prices", recorded_history)
    app = page()
    assert not runs and not histories
    app.button[0].click().run()
    assert not app.exception and runs == ["AAPL"]
    assert Counter(period for _, period, _ in histories) == {"6mo": 3, "3mo": 1, "1y": 2}
    assert len(figures(app)) == 5
    first = app.session_state["result"]
    assert first.status == "partial" and first.history.source == "mock"
    assert len(first.history.bars) == 180
    report_before = json.dumps(first.report, sort_keys=True)
    comparison_before = comparison_rows(first, first.history)
    assert "Report request: 1y" in text(app)
    assert "Different requested windows" in text(app)
    assert "recorded Close calculation input fingerprints match" in text(app)
    assert "Normalized history SHA-256" in text(app)
    basis_text = "\n".join(e.value for e in app.get("text"))
    assert "Report metric basis:" in basis_text and "Chart calculation basis: 6mo" in basis_text
    assert "365 bars" in basis_text and "calculation inputs: 365 Close values" in basis_text
    assert first.history.bars[0].date in basis_text and first.history.bars[-1].date in basis_text
    assert figures(app)[0]["data"][0]["type"] == "candlestick"
    assert len(figures(app)[0]["data"][0]["x"]) == 180
    assert all(f["layout"]["meta"]["symbol"] == "AAPL" for f in figures(app))
    assert all("Synthetic data" in f["layout"]["meta"]["data_label"] for f in figures(app))
    # Plotly events ignored; tabs are presentation-only. AppTest cannot click
    # client-side tabs or hover/zoom; we verify their data and ordinary reruns.
    assert len(app.tabs) == 7 and app.tabs[-1].label == "Agent Execution"
    assert all(not element.proto.selection_mode for element in app.get("plotly_chart"))
    original_history_calls = list(histories)
    for label in ("1M", "3M", "6M", "All Available"):
        app.radio(key="chart_range").set_value(label).run()
        assert not app.exception and runs == ["AAPL"] and histories == original_history_calls
        assert app.session_state["result"] is first
        assert json.dumps(first.report, sort_keys=True) == report_before
        assert comparison_rows(first, first.history) == comparison_before
        assert "Report request: 1y" in text(app) and "Different requested windows" in text(app)
        assert len(figures(app)[0]["data"][0]["x"]) <= 180
    app.run()
    assert runs == ["AAPL"] and histories == original_history_calls
    assert dict(metrics(app))["DCF / Share"] == "N/A"
    assert any(m.value == first.markdown for m in app.markdown)
    assert any(json.loads(j.value) == first.report for j in app.json)


def test_symbol_mode_provider_and_new_run_clear_old_charts(monkeypatch):
    calls = []
    original = adapter.run_analysis
    def recorded(*args, **kwargs):
        calls.append(args[0])
        return original(*args, **kwargs)
    monkeypatch.setattr(adapter, "run_analysis", recorded)
    app = page()
    app.button[0].click().run()
    first_id = app.session_state["result"].run_id
    app.radio(key="chart_range").set_value("1M").run()
    app.text_input(key="symbol").set_value("MSFT").run()
    assert not figures(app) and app.session_state["result"] is None and len(calls) == 1
    app.button[0].click().run()
    assert app.session_state["result"].run_id != first_id
    assert app.radio(key="chart_range").value == "All Available"
    assert all(f["layout"]["meta"]["symbol"] == "MSFT" for f in figures(app))
    app.radio(key="mode").set_value("Real").run()
    assert not figures(app) and app.session_state["result"] is None and len(calls) == 2
    app.selectbox(key="provider").set_value("akshare").run()
    assert not figures(app) and app.session_state["result"] is None and len(calls) == 2


def test_provider_change_clears_current_real_fixture_result(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "offline-placeholder")
    monkeypatch.setattr("app.evaluation.real_smoke.find_spec", lambda name: object())
    calls = []
    def stub(request, **kwargs):
        calls.append(request)
        return mapped_result(request, history_observation(source="yfinance"))
    monkeypatch.setattr(adapter, "run_analysis", stub)
    app = page()
    app.radio(key="mode").set_value("Real").run()
    app.checkbox(key="confirmation").check().run()
    app.button[0].click().run()
    assert len(figures(app)) == 5 and not app.exception
    assert all(f["layout"]["meta"]["mode"] == "Real" for f in figures(app))
    app.selectbox(key="provider").set_value("akshare").run()
    assert not figures(app) and app.session_state["result"] is None and len(calls) == 1
    assert not app.checkbox(key="confirmation").value


@pytest.mark.parametrize("change,expected_count,expected_text", [
    (None, 0, "no successful history observation"),
    ("empty", 0, "empty or invalid history sequence"),
    ("invalid", 0, "strictly positive"),
    ("close", 5, "Close only"),
    ("no_volume", 5, "Volume unavailable"),
    ("short", 3, "MACD history unavailable"),
])
def test_missing_invalid_and_partial_history_degrade_without_breaking_report(monkeypatch, change, expected_count, expected_text):
    obs = None
    if change:
        obs = history_observation(0 if change == "empty" else 5 if change == "short" else 100)
        if change == "invalid":
            obs = modify(obs, lambda p: p["bars"][2].update(close=0))
        if change == "close":
            obs = modify(obs, lambda p: [b.update(open=None) for b in p["bars"]])
        if change == "no_volume":
            obs = modify(obs, lambda p: [b.pop("volume") for b in p["bars"]])
    result = mapped_result(obs=obs)
    monkeypatch.setattr(adapter, "run_analysis", lambda *a, **k: result)
    app = page()
    app.button[0].click().run()
    assert not app.exception and len(figures(app)) == expected_count
    assert expected_text in text(app) and metrics(app)
    assert dict(metrics(app))["DCF / Share"] == "N/A"
    assert any(json.loads(j.value) == result.report for j in app.json)


def test_failed_new_request_never_keeps_successful_chart(monkeypatch):
    calls = []
    def runner(request, **kwargs):
        calls.append(request)
        if len(calls) == 1:
            return mapped_result(request, history_observation())
        return adapter.AnalysisResult(request.symbol, request.mode, "error", messages=[adapter.ERRORS["provider_error"]])
    monkeypatch.setattr(adapter, "run_analysis", runner)
    app = page()
    app.button[0].click().run()
    assert len(figures(app)) == 5
    app.button[0].click().run()
    assert not figures(app) and not metrics(app) and "Failed" in text(app) and not app.exception


@pytest.mark.parametrize("status,errors,label", [("timeout", ["run_timeout"], "Timed out"),
    ("error", ["LLM exception"], "Failed"), ("finished", ["tool_timeout"], "Partially completed"),
    ("finished", ["rate_limited"], "Upstream service restricted")])
def test_incomplete_current_run_keeps_only_current_safe_observations(monkeypatch, status, errors, label):
    result = mapped_result(obs=history_observation(), status=status, errors=errors)
    monkeypatch.setattr(adapter, "run_analysis", lambda *a, **k: result)
    app = page()
    app.button[0].click().run()
    assert len(figures(app)) == 5 and not app.exception and not app.success
    assert label in text(app)
    assert all(f["layout"]["meta"]["run_id"] == result.run_id for f in figures(app))


def test_invalid_symbol_and_no_data_have_no_chart(monkeypatch):
    app = page()
    app.text_input(key="symbol").set_value("../bad").run()
    app.button[0].click().run()
    assert not app.exception and not figures(app) and "Invalid stock symbol" in text(app)
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state_for(price=None), [])
    monkeypatch.setattr(adapter, "run_analysis", lambda *a, **k: result)
    app.text_input(key="symbol").set_value("AAPL").run()
    app.button[0].click().run()
    assert not figures(app) and "No usable data" in text(app) and not app.success


def test_figures_fail_independently_without_leaking_exception_details(monkeypatch):
    result = mapped_result(obs=history_observation())
    monkeypatch.setattr(adapter, "run_analysis", lambda *a, **k: result)
    def broken(*a, **k):
        raise ValueError("raw-provider-secret-never-display")
    monkeypatch.setattr(charts, "macd_figure", broken)
    app = page()
    app.button[0].click().run()
    assert not app.exception and len(figures(app)) == 4
    assert "could not be displayed" in text(app) and "raw-provider-secret" not in text(app)


def test_sessions_have_no_shared_history_or_chart_cache(monkeypatch):
    monkeypatch.setattr(adapter, "run_analysis", lambda *a, **k: mapped_result(obs=history_observation()))
    first, second = page(), page()
    first.button[0].click().run()
    assert len(figures(first)) == 5
    second.run()
    assert not figures(second) and "result" not in second.session_state


def test_mismatched_history_binding_is_withheld_from_page(monkeypatch):
    result = mapped_result(obs=history_observation())
    result.run_id = "different-run"
    monkeypatch.setattr(adapter, "run_analysis", lambda *a, **k: result)
    app = page()
    app.button[0].click().run()
    assert not app.exception and not figures(app) and "not bound" in text(app)
