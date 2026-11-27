"""Official Streamlit AppTest coverage. Install .[ui,dev,sqlite] to run all tests."""
import socket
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


def test_initial_empty_page_without_credentials_does_not_execute(monkeypatch):
    monkeypatch.setattr(adapter, "run_analysis", lambda *a, **kw: pytest.fail("Page load is not a submission"))
    app = page()
    assert app.title[0].value == "StockMind"
    assert app.radio(key="mode").value == "Demo"
    assert "Run an analysis to view the research report." in text(app)
    assert adapter.DEMO_NOTICE in text(app)
    assert not app.metric
    app.text_input(key="symbol").set_value("MSFT").run()
    app.run()
    assert not app.exception and not app.metric


def test_real_without_key_is_blocked_and_never_falls_back(monkeypatch):
    monkeypatch.setattr(adapter, "run_analysis", lambda *a, **kw: pytest.fail("No key must block submission"))
    app = page()
    app.radio(key="mode").set_value("Real").run()
    assert "OPENAI_API_KEY" in text(app)
    assert app.button[0].disabled
    app.checkbox(key="confirmation").check().run()
    assert app.button[0].disabled
    app.radio(key="mode").set_value("Demo").run()
    assert not app.button[0].disabled and not app.metric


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
    assert len(app.tabs) == 5
    assert "Partially completed" in text(app)
    assert "mock" in text(app)
    assert any(m.value == "Not available" for m in app.metric) is False  # price/RSI/P-E/vol/DD exist
    app.run()
    assert len(calls) == 1 and not app.exception
    app.text_input(key="symbol").set_value("MSFT").run()
    assert app.session_state["result"] is None
    assert not app.metric and len(calls) == 1
    app.button[0].click().run()
    assert len(calls) == 2
    assert app.session_state["result"].report["ticker"] == "MSFT"
    app.radio(key="mode").set_value("Real").run()
    assert not app.metric and app.session_state["result"] is None
    assert len(calls) == 2


def test_invalid_input_and_missing_values_are_rendered_safely():
    app = page()
    app.text_input(key="symbol").set_value("../bad").run()
    app.button[0].click().run()
    assert not app.exception
    assert "Invalid stock symbol" in text(app)
    assert not app.metric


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
    assert any(m.value == "123.45" for m in app.metric)
    assert any(m.value == "Not available" for m in app.metric)
    assert "Market as-of date:** Not available" in text(app)
    app.button[0].click().run()
    assert len(calls) == 2 and not app.exception
    assert "Failed" in text(app) and not app.metric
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
    assert not app.metric and len(calls) == 1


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
    assert first.metric
    second.run()
    assert not second.metric
    assert "result" not in second.session_state
