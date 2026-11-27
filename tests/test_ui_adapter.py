"""P4-A adapter tests: all model/provider calls are offline doubles."""
import asyncio
import json
import socket
from dataclasses import asdict
from types import SimpleNamespace

import pytest
from langchain_core.messages import AIMessage
from langsmith import get_tracing_context

from app.graph.workflow import _grounded_or_no_data_report
from app.models.demo import ScriptedReActDemoModel
from app.tools.base import ProviderRateLimitError
from app.ui import adapter


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("P4-A tests must not access external services")
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    for key in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "OPENAI_API_BASE", "OPENAI_BASE_URL", "ANTHROPIC_BASE_URL",
                "STOCKMIND_LLM_MODEL", "STOCKMIND_LLM_PROVIDER", "STOCKMIND_MAX_ITERATIONS", "STOCKMIND_RUN_TIMEOUT_SECONDS",
                "STOCKMIND_LLM_TIMEOUT_SECONDS", "STOCKMIND_TOOL_TIMEOUT_SECONDS"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setattr(adapter, "get_chat_model", forbidden)
    monkeypatch.setattr(adapter, "get_data_provider", forbidden)


@pytest.fixture
def ready(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "offline-test-key")
    monkeypatch.setattr("app.evaluation.real_smoke.find_spec", lambda name: object())


def state_for(*, ticker="AAPL", status="finished", errors=(), price=123.45, quote_extra=None):
    state = {"ticker": ticker, "language": "en", "status": status, "errors": list(errors), "observations": []}
    if price is not None:
        payload = {"ticker": ticker, "price": price, "currency": "USD", "source": "offline-fixture",
                   "timestamp": "2026-01-02T12:00:00Z", **(quote_extra or {})}
        state["observations"].append({"tool": "get_stock_price", "args": {"ticker": ticker}, "result": json.dumps(payload)})
    state["final_output"] = _grounded_or_no_data_report(state, ticker)
    return state


@pytest.mark.parametrize("value,expected", [(" aapl ", "AAPL"), ("BRK.B", "BRK.B"), ("BRK-B", "BRK-B"),
                                          ("600519", "600519"), (" 000001 ", "000001"), ("688001", "688001")])
def test_symbol_normalization(value, expected):
    assert adapter.validate_symbol(value) == expected


@pytest.mark.parametrize("value", ["", " ", "../AAPL", "AAPL MSFT", "BTC-USD", "00700.HK", "999999", 1])
def test_invalid_symbols_rejected(value):
    with pytest.raises(ValueError):
        adapter.validate_symbol(value)
    assert adapter.run_analysis(adapter.ResearchRequest(value)).status == "invalid"


@pytest.mark.parametrize("ticker", ["AAPL", "MSFT", "000001"])
def test_demo_runs_existing_graph_without_real_factories(ticker, monkeypatch, tmp_path):
    monkeypatch.setenv("STOCKMIND_DATA_PROVIDER", "akshare")
    monkeypatch.setenv("STOCKMIND_LLM_PROVIDER", "invalid-real-provider")
    monkeypatch.setenv("LANGSMITH_TRACING", "true")
    monkeypatch.setenv("STOCKMIND_TRACE_DIR", str(tmp_path / "must-not-be-created"))
    def forbidden(*args, **kwargs):
        pytest.fail("Agent's ambient model/provider factories must not be used")
    monkeypatch.setattr("app.agents.react_agent.get_chat_model", forbidden)
    monkeypatch.setattr("app.agents.react_agent.get_data_provider", forbidden)
    result = adapter.run_analysis(adapter.ResearchRequest(ticker))
    assert result.agent_status == "finished"
    assert result.status == "partial"  # DCF is honestly unavailable.
    assert result.report["ticker"] == ticker
    assert result.report["key_metrics"]["price"] is not None
    assert result.report["key_metrics"]["dcf_intrinsic_value"] is None
    assert len(result.tool_calls) == 15
    assert "mock" in result.report["key_metrics"]["data_sources"]
    assert not (tmp_path / "must-not-be-created").exists()


def test_demo_failure_does_not_switch_to_real(monkeypatch):
    monkeypatch.setattr(adapter, "build_demo_model", lambda *args: (_ for _ in ()).throw(RuntimeError("broken demo")))
    result = adapter.run_analysis(adapter.ResearchRequest("AAPL"))
    assert result.status == "error"
    assert result.report is None
    assert result.messages == [adapter.ERRORS["demo_unavailable"]]


@pytest.mark.parametrize("provider,key", [("openai", "OPENAI_API_KEY"), ("anthropic", "ANTHROPIC_API_KEY")])
def test_real_requires_selected_key(provider, key, monkeypatch):
    monkeypatch.setenv("STOCKMIND_LLM_PROVIDER", provider)
    monkeypatch.setenv("ANTHROPIC_API_KEY" if provider == "openai" else "OPENAI_API_KEY", "other-provider-placeholder")
    result = adapter.run_analysis(adapter.ResearchRequest("AAPL", "Real"), confirmed=True)
    assert result.status == "configuration"
    assert any(key in message for message in result.messages)
    assert result.report is None


def test_real_requires_confirmation(ready):
    result = adapter.run_analysis(adapter.ResearchRequest("AAPL", "Real"))
    assert result.status == "confirmation"
    assert result.report is None


@pytest.mark.parametrize("env,value", [("STOCKMIND_LLM_PROVIDER", "bad"), ("STOCKMIND_RUN_TIMEOUT_SECONDS", "nan"),
                                     ("STOCKMIND_MAX_ITERATIONS", "10000"), ("STOCKMIND_LLM_MODEL", "   "),
                                     ("OPENAI_BASE_URL", "https://user:secret@local.invalid")])
def test_invalid_configuration_is_safe(ready, monkeypatch, env, value):
    monkeypatch.setenv(env, value)
    result = adapter.run_analysis(adapter.ResearchRequest("AAPL", "Real"), confirmed=True)
    assert result.status == "configuration"
    assert "user:secret" not in str(result)


def test_market_provider_must_match_and_no_mock_selection(ready):
    for symbol, provider in [("000001", "yfinance"), ("AAPL", "mock"), ("AAPL", "unknown")]:
        result = adapter.run_analysis(adapter.ResearchRequest(symbol, "Real", provider), confirmed=True)
        assert result.status == "configuration"
    config, reasons = adapter.real_configuration(adapter.ResearchRequest("000001", "Real", "akshare"))
    assert config and not reasons


def test_real_path_uses_existing_agent_and_bounded_factory(ready, monkeypatch):
    recorded = {}
    class Provider(adapter.MockMarketDataProvider):
        def get_stock_price(self, ticker):
            return super().get_stock_price(ticker).model_copy(update={"source": "offline-fixture"})
    def llm_factory(provider, model, **options):
        assert get_tracing_context()["enabled"] is False
        recorded.update(llm=provider, model=model, options=options)
        return ScriptedReActDemoModel(messages=iter([
            AIMessage(content="", tool_calls=[{"name": "get_stock_price", "args": {"ticker": "AAPL"}, "id": "test1"}]),
            AIMessage(content="Done"),
        ]))
    def data_factory(name):
        recorded["financial"] = name
        return Provider()
    class RecordingAgent(adapter.StockMindAgent):
        def run(self, query, **kwargs):
            recorded["agent_config"] = self.config
            recorded["ticker"] = kwargs["ticker"]
            assert self.tracer.log_dir is None
            return super().run(query, **kwargs)
    monkeypatch.setattr(adapter, "get_chat_model", llm_factory)
    monkeypatch.setattr(adapter, "get_data_provider", data_factory)
    monkeypatch.setattr(adapter, "StockMindAgent", RecordingAgent)
    monkeypatch.setenv("OPENAI_BASE_URL", "https://gateway.invalid/v1")
    result = adapter.run_analysis(adapter.ResearchRequest("aapl", "Real"), confirmed=True)
    assert result.agent_status == "finished" and result.status == "partial"
    assert result.tool_calls == ["get_stock_price"]
    assert recorded["financial"] == "yfinance" and recorded["ticker"] == "AAPL"
    assert recorded["options"] == dict(max_retries=0, timeout=20, max_tokens=1024, base_url="https://gateway.invalid/v1")
    assert recorded["agent_config"].tool_retries == 0
    assert recorded["agent_config"].max_iterations == 8
    assert recorded["agent_config"].run_timeout_seconds == 60


@pytest.mark.parametrize("error,kind", [(ProviderRateLimitError("rate_limited: token=secret"), "rate_limited"),
                                      (TimeoutError("tool_timeout"), "provider_timeout"),
                                      (RuntimeError("private stack and password=secret"), "agent_error")])
def test_real_initialization_failure_is_sanitized(ready, monkeypatch, error, kind):
    monkeypatch.setattr(adapter, "get_chat_model", lambda *a, **kw: (_ for _ in ()).throw(error))
    result = adapter.run_analysis(adapter.ResearchRequest("AAPL", "Real"), confirmed=True)
    assert result.status == "error" and result.report is None
    assert result.messages == [adapter.ERRORS[kind]]
    assert "secret" not in str(result)


def test_mapping_keeps_currency_quote_date_and_retrieval_time_separate():
    state = state_for(ticker="600519", quote_extra={"currency": "CNY", "data_period": "latest daily close", "as_of": "2025-12-31"})
    result = adapter.map_state(adapter.ResearchRequest("600519", "Real", "akshare"), state, [])
    assert result.quote["as_of"] == "2025-12-31"
    assert result.quote["timestamp"] == "2026-01-02T12:00:00Z"
    assert result.quote["currency"] == "CNY"
    assert result.report["key_metrics"]["price"] == 123.45
    assert result.status == "partial"
    assert "Not available" not in result.markdown  # renderer preserves assembler text


def test_missing_quote_time_is_not_filled_from_retrieval_time():
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state_for(), [])
    assert result.quote["as_of"] is None
    assert result.quote["timestamp"]
    assert result.report["key_metrics"]["pe"] is None


@pytest.mark.parametrize("kind", ["report_ticker", "state_ticker", "price", "prose"])
def test_ungrounded_or_wrong_ticker_report_is_withheld(kind):
    state = state_for()
    if kind == "report_ticker":
        state["final_output"].ticker = "MSFT"
    elif kind == "state_ticker":
        state["ticker"] = "MSFT"
    elif kind == "price":
        state["final_output"].key_metrics["price"] = 999999
    else:
        state["final_output"].summary = "Guaranteed profit of $999999"
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state, [])
    assert result.status == "error" and result.report is None


def test_mock_observation_cannot_be_presented_as_real():
    state = state_for(quote_extra={"source": "mock"})
    result = adapter.map_state(adapter.ResearchRequest("AAPL", "Real"), state, [])
    assert result.status == "error" and result.report is None


@pytest.mark.parametrize("status,errors,expected", [
    ("timeout", ["llm_timeout"], "timeout"), ("error", ["LLM failed"], "error"),
    ("max_iterations", [], "error"), ("finished", ["rate_limited: Eastmoney"], "restricted"),
    ("finished", ["tool_timeout"], "partial"), ("finished", ["request_failed: network"], "partial"),
])
def test_partial_report_preserves_terminal_errors(status, errors, expected):
    state = state_for(status=status, errors=errors)
    result = adapter.map_state(adapter.ResearchRequest("AAPL", "Real"), state, [])
    assert result.status == expected and result.agent_status == status
    assert result.report["key_metrics"]["price"] == 123.45
    assert result.messages


def test_no_data_and_missing_report_are_not_success():
    state = state_for(price=None)
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state, [])
    assert result.status == "no_data"
    assert result.report["key_metrics"] == {}
    state["final_output"] = None
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state, [])
    assert result.status == "error" and result.report is None


def test_exception_secrets_never_enter_presentation_state(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "private-test-secret")
    error = "request_failed: private-test-secret at https://user:password@provider.invalid/?token=abc"
    state = state_for(errors=[error], quote_extra={"note": "private-test-secret token=unknown-secret"})
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state, [])
    serialized = json.dumps(asdict(result), allow_nan=False)
    assert "private-test-secret" not in serialized
    assert "unknown-secret" not in serialized
    assert "user:password" not in serialized
    assert "provider.invalid" not in serialized
    assert result.messages == [adapter.ERRORS["provider_error"]]


def test_one_shot_session_and_failure_clear_previous_success():
    calls, session = [], {"result": "OLD SUCCESS"}
    def runner(request, **kwargs):
        assert session["result"] is None
        calls.append(request)
        # A rerun while the call is active must not submit again.
        assert adapter.execute_once(session, "second", request, runner=runner) is None
        return adapter.AnalysisResult(request.symbol, request.mode, "error")
    request = adapter.ResearchRequest("AAPL")
    first = adapter.execute_once(session, "first", request, runner=runner)
    assert first.status == "error" and first.report is None
    assert adapter.execute_once(session, "first", request, runner=runner) is first
    assert len(calls) == 1
    other_session = {}
    assert other_session.get("result") is None


def test_cancellation_propagates_and_clears_busy():
    session = {"result": "old"}
    def cancelled(*args, **kwargs):
        raise asyncio.CancelledError()
    with pytest.raises(asyncio.CancelledError):
        adapter.execute_once(session, "cancel", adapter.ResearchRequest("AAPL"), runner=cancelled)
    assert session["busy"] is False and session["result"] is None


def test_trace_attempts_not_requested_tools_are_displayed():
    state = state_for()
    state["tool_calls"] = [{"name": "never_executed"}]
    events = [SimpleNamespace(event_type="tool_call", tool_name="get_stock_price"),
              SimpleNamespace(event_type="tool_skipped", tool_name="never_executed")]
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state, events)
    assert result.tool_calls == ["get_stock_price"]


def test_real_invalid_symbol_has_specific_guidance(ready):
    result = adapter.run_analysis(adapter.ResearchRequest("../bad", "Real"), confirmed=True)
    assert result.status == "invalid"
    _, reasons = adapter.real_configuration(adapter.ResearchRequest("../bad", "Real"))
    assert reasons == [adapter.ERRORS["invalid_symbol"]]


def test_assembly_failure_has_explicit_report_error():
    state = state_for()
    state["observations"][0]["result"] = "[]"
    state["final_output"] = _grounded_or_no_data_report(state, "AAPL")
    assert "assembly failed" in str(state["final_output"].uncertainty)
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state, [])
    assert result.status == "error" and result.report is None
    assert result.messages == [adapter.ERRORS["report_error"]]


@pytest.mark.parametrize("language", ["en", "zh"])
def test_shared_markdown_renderer_keeps_legacy_facade_and_all_sections(language):
    import ast
    from pathlib import Path
    from app.reporting.markdown import report_to_markdown
    tree = ast.parse((Path(__file__).resolve().parents[1] / "web/app.py").read_text())
    selected = [node for node in tree.body if (
        isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in {"DISCLAIMER_EN", "DISCLAIMER_ZH"}
                                            for t in node.targets)) or (
        isinstance(node, ast.FunctionDef) and node.name == "report_to_markdown")]
    scope = {"_report_to_markdown": report_to_markdown}
    exec(compile(ast.Module(body=selected, type_ignores=[]), "legacy_renderer", "exec"), scope)
    report = state_for()["final_output"]
    legacy = scope["report_to_markdown"](report, language)
    disclaimer = scope["DISCLAIMER_ZH" if language == "zh" else "DISCLAIMER_EN"]
    assert legacy == report_to_markdown(report, language, disclaimer=disclaimer)
    current = report_to_markdown(report, language)
    assert report.summary in current and report.valuation_analysis in current
    assert report.conclusion in current
    assert "Scripted Demo" not in current
