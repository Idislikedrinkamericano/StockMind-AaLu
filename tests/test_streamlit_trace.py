"""Offline AppTest of post-run trace display, isolation and request boundaries."""
import copy
import json
import socket

import pytest

from app.ui import adapter
from tests.test_streamlit_ui import page, text, metrics


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def forbidden(*a, **kw): pytest.fail("No real requests in trace UI tests")
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr(adapter, "get_chat_model", forbidden)
    monkeypatch.setattr(adapter, "get_data_provider", forbidden)
    monkeypatch.setattr("dotenv.load_dotenv", lambda *a, **kw: False)
    for key in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "STOCKMIND_LLM_PROVIDER", "STOCKMIND_LLM_MODEL", "STOCKMIND_RUN_TIMEOUT_SECONDS",
                "STOCKMIND_LLM_TIMEOUT_SECONDS", "STOCKMIND_TOOL_TIMEOUT_SECONDS", "STOCKMIND_MAX_ITERATIONS"):
        monkeypatch.delenv(key, raising=False)


def test_empty_and_missing_key_preflight_never_invent_run(monkeypatch):
    monkeypatch.setattr(adapter, "run_analysis", lambda *a, **kw: pytest.fail("No submission authorized"))
    app = page()
    assert "No analysis has been executed" in text(app)
    assert "Actual Execution Timeline" not in text(app)
    app.radio(key="mode").set_value("Real").run()
    assert app.button[0].disabled and "Preflight blocked" in text(app)
    assert "OPENAI_API_KEY" in text(app) and "Actual Execution Timeline" not in text(app)


def test_demo_actual_trace_summary_inspector_and_evidence_are_session_bound(monkeypatch):
    runs, histories = [], []
    run, history = adapter.StockMindAgent.run, adapter.MockMarketDataProvider.get_historical_prices
    def recorded_run(self, *a, **kw):
        runs.append(kw["ticker"])
        return run(self, *a, **kw)
    def recorded_history(self, *a, **kw):
        histories.append(a)
        return history(self, *a, **kw)
    monkeypatch.setattr(adapter.StockMindAgent, "run", recorded_run)
    monkeypatch.setattr(adapter.MockMarketDataProvider, "get_historical_prices", recorded_history)
    app = page()
    app.button[0].click().run()
    assert not app.exception and len(app.tabs) == 7 and app.tabs[-1].label == "Agent Execution"
    first = app.session_state["result"]
    trace = first.trace
    assert trace["counts"]["tool_attempts"] == 15 and trace["counts"]["unavailable_results"] == 1
    assert trace["agent_status"] == "finished" and trace["report_status"] == "partial"
    assert len(histories) == 6 and runs == ["AAPL"]
    assert dict(metrics(app))["Tool Attempts"] == "15"
    assert "Actual Execution Timeline" in text(app) and "Tool Call Inspector" in text(app)
    assert "No autonomous LLM decisions" in text(app) and "not live monitoring" in text(app)
    assert "key_metrics.max_drawdown" in text(app) and "observations[14]:calculate_drawdown" in text(app)
    assert any(json.loads(e.value).get("execution_id") == trace["tools"][0]["execution_id"] for e in app.json if isinstance(json.loads(e.value), dict))
    timeline = next(d for d in app.dataframe if "Event" in d.value.columns)
    assert list(timeline.value["Sequence"]) == [e["sequence"] for e in trace["events"]]
    assert list(timeline.value["Event"]) == [e["event_type"] for e in trace["events"]]
    original = copy.deepcopy(trace)
    for label in ("1M", "3M", "6M", "All Available"):
        app.radio(key="chart_range").set_value(label).run()
        assert app.session_state["result"].trace == original
        assert len(histories) == 6 and runs == ["AAPL"]
    app.run()  # Expanders are eagerly rendered; reading them does not call the runner.
    assert app.session_state["result"].trace == original and runs == ["AAPL"]
    second = page()
    assert "Actual Execution Timeline" not in text(second)
    app.text_input(key="symbol").set_value("MSFT").run()
    assert "Actual Execution Timeline" not in text(app)
    app.button[0].click().run()
    assert app.session_state["result"].trace["run_id"] != trace["run_id"]
    app.radio(key="mode").set_value("Real").run()
    app.selectbox(key="provider").set_value("akshare").run()
    assert app.session_state["result"] is None and "Actual Execution Timeline" not in text(app)


def test_failure_run_does_not_show_previous_success_trace(monkeypatch):
    first = adapter.run_analysis(adapter.ResearchRequest("AAPL"))
    calls = []
    def run(request, **kw):
        calls.append(request)
        return first if len(calls) == 1 else adapter.AnalysisResult("AAPL", "Demo", "error", messages=[adapter.ERRORS["agent_error"]])
    monkeypatch.setattr(adapter, "run_analysis", run)
    app = page()
    app.button[0].click().run()
    assert first.run_id in text(app)
    app.button[0].click().run()
    assert first.run_id not in text(app) and "No bound execution trace" in text(app)
    assert "Failed" in text(app) and not app.exception


def test_report_failure_keeps_real_execution_timeline_visible(monkeypatch):
    def broken(*a, **kw): raise RuntimeError("raw-private-assembly")
    monkeypatch.setattr("app.graph.workflow.build_grounded_report", broken)
    app = page()
    app.button[0].click().run()
    assert not app.exception and app.session_state["result"].report is None
    assert "Actual Execution Timeline" in text(app) and "Tool Call Inspector" in text(app)
    assert "Failed" in text(app) and "raw-private-assembly" not in text(app)


def test_mismatched_or_truncated_trace_is_not_presented_as_complete(monkeypatch):
    result = adapter.run_analysis(adapter.ResearchRequest("AAPL"))
    result.trace["incomplete"] = True
    monkeypatch.setattr(adapter, "run_analysis", lambda *a, **kw: result)
    app = page()
    app.button[0].click().run()
    assert "Execution record incomplete" in text(app)
    result.trace["financial_provider"] = "other-provider"
    app.run()
    assert "No bound execution trace" in text(app)
    assert "Actual Execution Timeline" not in text(app)


def test_trace_html_metadata_is_escaped_and_details_are_not_raw_payload(monkeypatch):
    result = adapter.run_analysis(adapter.ResearchRequest("AAPL"))
    result.trace["evidence"][0]["source"] = '<script>alert("x")</script>'
    monkeypatch.setattr(adapter, "run_analysis", lambda *a, **kw: result)
    app = page()
    app.button[0].click().run()
    assert not app.exception
    assert '<script>alert("x")</script>' not in text(app)
    assert "&lt;script&gt;" in text(app)
    assert all('"bars":' not in json.dumps(record) for record in result.trace["tools"])
