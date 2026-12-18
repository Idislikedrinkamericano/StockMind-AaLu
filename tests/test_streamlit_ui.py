"""Official Streamlit AppTest coverage. Install .[ui,dev,sqlite] to run all tests."""
import socket
from html.parser import HTMLParser
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from app.ui import adapter
from tests.test_ui_adapter import state_for

PAGE = Path(__file__).resolve().parents[1] / "app/ui/streamlit_app.py"


@pytest.fixture(autouse=True)
def offline_page(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("Page tests must not access external services")
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr("dotenv.load_dotenv", lambda *a, **kw: False)
    monkeypatch.setattr(adapter, "get_chat_model", forbidden)
    monkeypatch.setattr(adapter, "get_data_provider", forbidden)
    for key in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "STOCKMIND_LLM_PROVIDER", "STOCKMIND_LLM_MODEL",
                "OPENAI_API_BASE", "OPENAI_BASE_URL", "STOCKMIND_MAX_ITERATIONS", "STOCKMIND_RUN_TIMEOUT_SECONDS",
                "STOCKMIND_LLM_TIMEOUT_SECONDS", "STOCKMIND_TOOL_TIMEOUT_SECONDS"):
        monkeypatch.delenv(key, raising=False)


def page():
    result = AppTest.from_file(PAGE, default_timeout=15).run()
    assert not result.exception
    return result


def text(app):
    return "\n".join(str(element.value) for kind in ("markdown", "caption", "info", "warning", "error", "success")
                     for element in getattr(app, kind))


def metrics(app):
    """Read the semantic dt/dd metric cards after replacing native st.metric."""
    class Cards(HTMLParser):
        def __init__(self):
            super().__init__(); self.kind = None; self.label = ""; self.value = ""; self.values = []
        def handle_starttag(self, tag, attrs):
            if tag == "dt": self.kind = "label"; self.label = ""
            if tag == "dd": self.kind = "value"; self.value = ""
        def handle_data(self, data):
            if self.kind == "label": self.label += data
            if self.kind == "value": self.value += data
        def handle_endtag(self, tag):
            if tag == "dd": self.values.append((self.label, self.value))
            if tag in {"dt", "dd"}: self.kind = None
    parser = Cards()
    for element in app.markdown:
        parser.feed(element.value)
    return parser.values


def test_initial_empty_page_without_credentials_does_not_execute(monkeypatch):
    monkeypatch.setattr(adapter, "run_analysis", lambda *a, **kw: pytest.fail("Page load is not a submission"))
    app = page()
    assert "<h1>StockMind</h1>" in text(app)
    assert app.radio(key="mode").value == "Demo"
    assert "No analysis has been executed yet." in text(app)
    assert adapter.DEMO_NOTICE in text(app)
    assert not metrics(app)
    app.text_input(key="symbol").set_value("MSFT").run()
    app.run()
    assert not app.exception and not metrics(app)


def test_real_without_key_is_blocked_and_never_falls_back(monkeypatch):
    monkeypatch.setattr(adapter, "run_analysis", lambda *a, **kw: pytest.fail("No key must block submission"))
    app = page()
    app.radio(key="mode").set_value("Real").run()
    assert "OPENAI_API_KEY" in text(app)
    assert app.button[0].disabled
    app.checkbox(key="confirmation").check().run()
    assert app.button[0].disabled
    app.radio(key="mode").set_value("Demo").run()
    assert not app.button[0].disabled and not metrics(app)


def test_demo_button_executes_once_and_rerun_does_not_repeat(monkeypatch):
    calls = []
    original = adapter.run_analysis
    def recorded(request, **kwargs):
        calls.append(request)
        return original(request, **kwargs)
    monkeypatch.setattr(adapter, "run_analysis", recorded)
    app = page()
    app.button[0].click().run()
    assert not app.exception
    assert len(calls) == 1
    assert app.session_state["result"].agent_status == "finished"
    assert app.session_state["result"].symbol == "AAPL"
    assert len(app.tabs) == 7 and app.tabs[-1].label == "Agent Execution"
    assert "Partially completed" in text(app)
    assert "mock" in text(app)
    assert len(metrics(app)) >= 6
    assert all(value != "N/A" for _, value in metrics(app)[:6])  # observed headline metrics
    assert dict(metrics(app))["DCF / Share"] == "N/A"
    app.run()
    assert len(calls) == 1 and not app.exception
    app.text_input(key="symbol").set_value("MSFT").run()
    assert app.session_state["result"] is None
    assert not metrics(app) and len(calls) == 1
    app.button[0].click().run()
    assert len(calls) == 2
    assert app.session_state["result"].report["ticker"] == "MSFT"
    app.radio(key="mode").set_value("Real").run()
    assert not metrics(app) and app.session_state["result"] is None
    assert len(calls) == 2


def test_invalid_input_and_missing_values_are_rendered_safely():
    app = page()
    app.text_input(key="symbol").set_value("../bad").run()
    app.button[0].click().run()
    assert not app.exception
    assert "Invalid stock symbol" in text(app)
    assert not metrics(app)


def test_failed_submission_clears_previous_report(monkeypatch):
    calls = []
    def run(request, **kwargs):
        calls.append(request)
        if len(calls) == 1:
            return adapter.map_state(request, state_for(), [])
        return adapter.AnalysisResult(request.symbol, request.mode, "error", messages=[adapter.ERRORS["agent_error"]])
    monkeypatch.setattr(adapter, "run_analysis", run)
    app = page()
    app.button[0].click().run()
    assert dict(metrics(app))["Available Price"] == "123.45 USD"
    assert dict(metrics(app))["P/E"] == "N/A"
    assert "<td>Market as-of date</td><td>N/A</td>" in text(app)
    app.button[0].click().run()
    assert len(calls) == 2 and not app.exception
    assert "Failed" in text(app) and not metrics(app)
    assert app.session_state["result"].report is None


def test_real_confirmation_is_consumed_and_not_replayed(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "offline-test-key")
    monkeypatch.setattr("app.evaluation.real_smoke.find_spec", lambda name: object())
    calls = []
    def run(request, **kwargs):
        calls.append((request, kwargs))
        return adapter.map_state(request, state_for(errors=["rate_limited: provider"]), [])
    monkeypatch.setattr(adapter, "run_analysis", run)
    app = page()
    app.radio(key="mode").set_value("Real").run()
    assert app.button[0].disabled
    app.checkbox(key="confirmation").check().run()
    assert not app.button[0].disabled and not calls
    app.button[0].click().run()
    assert not app.exception and len(calls) == 1
    assert calls[0][1]["confirmed"] is True and calls[0][0].mode == "Real"
    assert not app.checkbox(key="confirmation").value
    assert app.button[0].disabled
    assert "Upstream service restricted" in text(app)
    assert "do not repeatedly click" in text(app)
    app.run()
    assert len(calls) == 1
    app.checkbox(key="confirmation").check().run()
    app.selectbox(key="provider").set_value("akshare").run()
    assert not app.checkbox(key="confirmation").value
    assert not metrics(app) and len(calls) == 1


@pytest.mark.parametrize("status,errors,price,label", [
    ("finished", [], None, "No usable data"),
    ("timeout", ["run_timeout"], 123.45, "Timed out"),
    ("error", ["LLM failed"], 123.45, "Failed"),
    ("finished", ["tool_timeout"], 123.45, "Partially completed"),
])
def test_safe_incomplete_reports_are_not_displayed_as_success(monkeypatch, status, errors, price, label):
    monkeypatch.setattr(adapter, "run_analysis", lambda request, **kw: adapter.map_state(
        request, state_for(status=status, errors=errors, price=price), []))
    app = page()
    app.button[0].click().run()
    assert not app.exception
    assert label in text(app) and not app.success
    assert app.session_state["result"].agent_status == status


def test_sessions_do_not_share_results(monkeypatch):
    monkeypatch.setattr(adapter, "run_analysis", lambda request, **kw: adapter.map_state(request, state_for(), []))
    first, second = page(), page()
    first.button[0].click().run()
    assert metrics(first)
    second.run()
    assert not metrics(second)
    assert "result" not in second.session_state


def test_terminal_controls_empty_state_and_settings_have_clear_hierarchy():
    app = page()
    assert app.button[0].label == "Run Research"
    assert app.text_input(key="symbol") not in app.sidebar.text_input
    assert app.radio(key="mode") not in app.sidebar.radio
    assert "AI Equity Research Terminal" in text(app)
    assert "Awaiting research" in text(app)
    for capability in ("Market &amp; Technical Research", "Fundamentals &amp; Valuation", "Evidence &amp; Risk Analysis"):
        assert capability in text(app)
    assert {e.label for e in app.sidebar.expander} == {"Advanced Settings", "Coverage & data policy"}
    assert all(not e.proto.expanded for e in app.sidebar.expander)
    assert not metrics(app) and not app.json


def test_demo_financial_units_provenance_and_full_reports_are_accessible():
    from app.ui import formatting as fmt
    app = page()
    app.button[0].click().run()
    result = app.session_state["result"]
    km = result.report["key_metrics"]
    values = dict(metrics(app))
    assert values["Revenue"] == fmt.compact_number(km["revenue"])
    assert values["Net Income"] == fmt.compact_number(km["net_income"])
    assert values["P/E"] == fmt.multiple(km["pe"])
    assert values["Historical Return"] == fmt.percentage(km["change"], signed=True)
    assert values["DCF / Share"] == "N/A"
    assert "Statement currency: N/A" in text(app)  # do not inherit Mock quote USD
    assert "Full Research Report" in [e.label for e in app.expander]
    assert "Developer details · structured JSON" in [e.label for e in app.expander]
    assert any(m.value == result.markdown and not m.proto.allow_html for m in app.markdown)
    assert any(__import__("json").loads(item.value) == result.report for item in app.json)
    assert "mock" in text(app) and "Market as-of" in text(app)
    assert "UTC" in text(app)
    assert "<td>Moving Average</td><td>N/A</td>" not in text(app)
    assert not app.exception


def test_untrusted_report_news_and_source_text_never_become_executable_html(monkeypatch):
    from tests.test_ui_presentation import Tags
    malicious = '<img src=x onerror="alert(1)"><script>secret()</script>'
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state_for(), [])
    # Isolate the presentation boundary; no real model/provider is involved.
    result.report["summary"] = malicious
    result.report["news_analysis"] = malicious
    result.report["bull_case"] = [malicious]
    result.report["uncertainty"] = [malicious]
    result.report["key_metrics"]["data_sources"] = [malicious]
    result.sources[0]["source"] = malicious
    result.markdown = malicious
    monkeypatch.setattr(adapter, "run_analysis", lambda *a, **kw: result)
    app = page()
    app.button[0].click().run()
    parser = Tags()
    for node in app.markdown:
        if node.proto.allow_html:
            parser.feed(node.value)
    assert not {"img", "script", "iframe"} & set(parser.tags)
    assert not any(name.startswith("on") for name, _ in parser.attributes)
    assert malicious in "".join(parser.visible)  # visible escaped content, not silently removed
    assert any(node.value == malicious and not node.proto.allow_html for node in app.markdown)
    assert not app.exception


def test_date_labels_preserve_three_distinct_times(monkeypatch):
    state = state_for(quote_extra={"as_of": "2025-12-31"})
    state["final_output"].generated_at = "2026-01-03T08:00:00-08:00"
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state, [])
    monkeypatch.setattr(adapter, "run_analysis", lambda *a, **kw: result)
    app = page()
    app.button[0].click().run()
    content = text(app)
    assert "Report generated · 03 Jan 2026 · 16:00:00 UTC" in content
    assert "<td>Market as-of date</td><td>31 Dec 2025</td>" in content
    assert "<td>Data retrieved at</td><td>02 Jan 2026 · 12:00:00 UTC</td>" in content


def test_completed_report_uses_success_label_and_rerun_keeps_result(monkeypatch):
    # Map a valid report first; use a presentation stub for the fully completed status.
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state_for(), [])
    result.status = "success"
    count = []
    def run(*a, **kw):
        count.append(1)
        return result
    monkeypatch.setattr(adapter, "run_analysis", run)
    app = page()
    app.button[0].click().run()
    assert app.success[0].value == "Completed"
    assert dict(metrics(app))["Available Price"] == "123.45 USD"
    app.run()
    assert count == [1] and app.session_state["result"] is result


def test_running_state_blocks_new_submissions_without_fake_progress(monkeypatch):
    monkeypatch.setattr(adapter, "run_analysis", lambda *a, **kw: pytest.fail("Running rerun is not a new submission"))
    app = page()
    app.session_state["busy"] = True
    app.run()
    assert app.button[0].disabled
    assert app.radio(key="mode").disabled and app.text_input(key="symbol").disabled
    assert "Research in progress. No additional request has been started." in text(app)
    assert not metrics(app) and not app.get("progress")
