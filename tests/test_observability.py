"""Actual offline workflow boundaries, safe projections and isolation."""
import asyncio
import copy
import json
import socket
import threading
from datetime import datetime, timezone

import pytest
from langchain_core.messages import AIMessage
from langchain_core.tools import StructuredTool
from langsmith import tracing_context

from app.agents.react_agent import StockMindAgent
from app.graph.workflow import AgentConfig
from app.models.demo import build_demo_model
from app.observability import tracing
from app.observability.safety import SafeProjection
from app.observability.tracing import TraceCollector, record_trace
from app.tools import build_tools
from app.tools.base import ProviderRateLimitError
from app.tools.providers import MockMarketDataProvider
from app.ui import adapter
from app.ui.trace_adapter import build_trace, current_trace
from tests.test_finalize import CountingResearchModel


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def forbidden(*a, **kw):
        pytest.fail("Observability must not access real services")
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr(adapter, "get_chat_model", forbidden)
    monkeypatch.setattr(adapter, "get_data_provider", forbidden)


def call(name="get_stock_price", ticker="AAPL", call_id="call-1", **args):
    return {"name": name, "args": {"ticker": ticker, **args}, "id": call_id}


def agent_for(tools, messages, *, tracer=None, **limits):
    return StockMindAgent(llm=CountingResearchModel(responses=messages), tools=tools,
        tracer=tracer or TraceCollector(detailed=True),
        config=AgentConfig(**{"tool_retries": 0, "run_timeout_seconds": 5, "llm_timeout_seconds": 1, **limits}))


def mapped(agent, state):
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state, agent.tracer.events)
    result.trace = build_trace(result, agent.tracer, state, financial_provider="mock", model_provider="fixture", model="CountingResearchModel")
    return result


def test_collector_utc_sequence_freezes_monotonic_duration_and_ignores_late_records(monkeypatch):
    now = [10.0]
    monkeypatch.setattr(tracing.time, "perf_counter", lambda: now[0])
    utc = datetime(2026, 12, 3, 12, tzinfo=timezone.utc)
    monkeypatch.setattr(tracing, "_utc_now", lambda: utc)
    tracer = TraceCollector(detailed=True)
    first = tracer.start_run("PRIVATE PROMPT NOT RETAINED")
    now[0] = 10.25
    tracer.record(event_type="run_end", final_status="finished", latency_ms=250)
    assert tracer.total_latency_ms() == 250 and tracer.started_at == tracer.finished_at == utc
    snapshot = copy.deepcopy(tracer.events)
    now[0] = 100
    tracer.record(event_type="late", run_id=first)
    assert tracer.events == snapshot and tracer.total_latency_ms() == 250
    assert [e.sequence for e in tracer.events] == [1, 2]
    assert len({e.event_id for e in tracer.events}) == 2
    assert all(e.timestamp.utcoffset().total_seconds() == 0 for e in tracer.events)
    assert "PRIVATE PROMPT" not in str(tracer.events)
    second = tracer.start_run("new")
    tracer.record(event_type="late", run_id=first)
    tracer.close(first)
    assert tracer.finished_at is None
    assert first != second and len(tracer.events) == 1 and tracer.events[0].sequence == 1
    assert "unavailable" in tracer.summarize() and "Estimated cost" not in tracer.summarize()


def test_bounded_records_and_payload_truncation_are_explicit():
    tracer = TraceCollector(detailed=True, max_events=2)
    tracer.start_run("query")
    tracer.record(event_type="tool_start", tool_input={"ticker": "A" * 1000, "prompt": "never retain"})
    tracer.record(event_type="run_end", final_status="finished")
    assert len(tracer.events) == 2 and tracer.dropped_events == 1 and tracer.incomplete
    assert tracer.finished_at is not None
    assert "never retain" not in str(tracer.events)
    projection = SafeProjection(payload_limit=100)
    assert projection.bounded({"values": list(range(100))})["_truncated"]
    assert projection.truncated


def test_nested_credentials_urls_paths_and_model_text_never_enter_detailed_serialization(monkeypatch, tmp_path):
    monkeypatch.setenv("OPENAI_API_KEY", "private-fixture-key")
    tracer = TraceCollector(detailed=True, log_dir=tmp_path)
    tracer.start_run("hidden prompt private-fixture-key")
    tracer.record(event_type="tool_call", tool_name="get_stock_price",
        tool_input={"ticker": "AAPL", "Authorization": "Bearer unknown-token", "nested": {"password": "secret"}},
        tool_output=json.dumps({"ticker": "AAPL", "price": 123, "source": "private-fixture-key https://user:pass@bad.invalid/private",
            "response": "HIDDEN MODEL REASONING", "value": {"Authorization": "bad-auth", "system_prompt": "hidden-system", "valid": 1},
            "inputs": {"ticker": "AAPL", "cookie": "session-private", "nested": {"api_key": "unknown-key", "password": "nested-pass"}}}),
        error="Traceback /Users/person/private.file Authorization: Bearer raw-credential")
    serialized = (tmp_path / f"trace_{tracer.run_id}.jsonl").read_text()
    for secret in ("private-fixture-key", "unknown-token", "HIDDEN MODEL REASONING", "hidden-system", "session-private", "unknown-key", "nested-pass", "raw-credential", "/Users/person", "user:pass"):
        assert secret not in serialized
    assert json.loads(tracer.events[-1].tool_output)["price"] == 123
    assert tracer.events[-1].error == "execution_error: details withheld"


def test_real_workflow_evidence_ids_repeated_tools_and_retry_are_not_name_joins():
    requests = []
    async def price(ticker: str, slot: int = 0):
        requests.append(slot)
        if slot == 1 and requests.count(slot) == 1:
            raise RuntimeError("offline transient")
        return json.dumps({"ticker": ticker, "price": 100 + slot, "source": "mock"})
    tool = StructuredTool.from_function(coroutine=price, name="get_stock_price", description="Fixture")
    agent = agent_for([tool], [AIMessage(content="", tool_calls=[call(slot=1), call(call_id="call-2", slot=2)]), AIMessage(content="done")],
                      tool_retries=1, retry_backoff_seconds=0, retry_jitter=0)
    with tracing_context(enabled=False):
        state = agent.run("Fixture", ticker="AAPL", thread_id="test-evidence")
    result = mapped(agent, state)
    trace = result.trace
    assert trace["counts"]["tool_attempts"] == 3
    assert trace["counts"]["failed_tools"] == 1 and trace["counts"]["successful_tools"] == 2
    assert len({t["execution_id"] for t in trace["tools"]}) == 3
    first = trace["evidence"][0]
    assert first["field"] == "key_metrics.price" and first["value"] == 101
    assert first["observation_ref"] == "observations[0]:get_stock_price"
    assert first["execution_id"].endswith("request:0:attempt:2")
    assert [t["observation_status"] for t in trace["tools"]].count("rejected") == 1
    assert trace["counts"]["provider_requests"] is None
    assert agent.get_state("test-evidence").values["metadata"]["report_evidence"]["fields"]["key_metrics.price"]["execution_id"] == first["execution_id"]
    assert result.trace["duration_ms"] is not None


@pytest.mark.parametrize("scenario,expected_status,expected_category,attempts", [
    ("exception", "failed", "execution_error", 1), ("rate", "failed", "rate_limit", 1),
    ("timeout", "timeout", "tool_timeout", 1), ("args", "rejected", "invalid_arguments", 1),
    ("ticker", "rejected", "wrong_ticker", 0), ("unknown", "rejected", "unknown_tool", 0),
])
def test_tool_failures_and_rejections_are_distinguished(monkeypatch, scenario, expected_status, expected_category, attempts):
    async def price(ticker: str):
        if scenario == "rate": raise ProviderRateLimitError("rate limit credential=do-not-display")
        if scenario == "exception": raise RuntimeError("private unstructured error")
        return json.dumps({"ticker": ticker, "price": 100, "source": "mock"})
    tool = StructuredTool.from_function(coroutine=price, name="get_stock_price", description="Fixture")
    request = call(ticker="AMD" if scenario == "ticker" else "AAPL", name="bad_tool" if scenario == "unknown" else tool.name)
    if scenario == "args": request["args"] = {"ticker": {"bad": 1}}
    # No State ticker for the schema case so it reaches tool schema validation.
    if scenario == "timeout":
        async def timed_out(*args): raise TimeoutError
        monkeypatch.setattr("app.graph.workflow._ainvoke_tool_with_timeout", timed_out)
    agent = agent_for([tool], [AIMessage(content="", tool_calls=[request]), AIMessage(content="done")], tool_retries=0)
    state = agent.run("Fixture", ticker=None if scenario == "args" else "AAPL")
    if scenario == "args":
        # Test only trace (unknown result ticker); report safety remains unchanged.
        result = adapter.AnalysisResult("AAPL", "Demo", "error", run_id=agent.tracer.run_id, financial_provider="mock")
        trace = build_trace(result, agent.tracer, state, financial_provider="mock", model_provider="fixture", model="fixture")
    else: trace = mapped(agent, state).trace
    assert trace["counts"]["tool_attempts"] == attempts
    assert len(trace["tools"]) == 1
    assert trace["counts"]["rejected_requests"] == int(expected_status == "rejected")
    assert trace["tools"][0]["status"] == expected_status
    assert trace["tools"][0]["error_category"] == expected_category
    assert trace["counts"]["observation_count"] == 0
    assert "do-not-display" not in json.dumps(trace) and "private unstructured error" not in json.dumps(trace)


@pytest.mark.parametrize("kind", ["unavailable", "wrong_ticker", "nonfinite"])
def test_returned_tool_is_not_automatically_valid_evidence(kind):
    async def price(ticker: str):
        return json.dumps({"ticker": "AMD" if kind == "wrong_ticker" else ticker,
            "price": None if kind == "unavailable" else float("nan") if kind == "nonfinite" else 100, "source": "mock"})
    tool = StructuredTool.from_function(coroutine=price, name="get_stock_price", description="Fixture")
    agent = agent_for([tool], [AIMessage(content="", tool_calls=[call()]), AIMessage(content="done")])
    state = agent.run("Fixture", ticker="AAPL")
    result = mapped(agent, state)
    assert result.trace["counts"]["successful_tools"] == 1
    assert not any(r["status"] == "linked" and r["field"] == "key_metrics.price" for r in result.trace["evidence"])
    if kind == "wrong_ticker":
        assert result.trace["counts"]["rejected_observations"] == 1
    if kind == "unavailable":
        assert result.trace["counts"]["unavailable_results"] == 1
        assert result.trace["counts"]["failed_tools"] == 0


def test_duplicate_skipped_request_has_no_fake_attempt():
    async def price(ticker: str): return json.dumps({"ticker": ticker, "price": 100, "source": "mock"})
    tool = StructuredTool.from_function(coroutine=price, name="get_stock_price", description="Fixture")
    agent = agent_for([tool], [AIMessage(content="", tool_calls=[call(), call(call_id="second")]), AIMessage(content="done")])
    result = mapped(agent, agent.run("Fixture", ticker="AAPL"))
    assert result.trace["counts"]["tool_attempts"] == 1
    assert result.trace["counts"]["skipped_requests"] == 1
    skipped = next(r for r in result.trace["tools"] if r["status"] == "skipped")
    assert not skipped["attempted"] and skipped["reason"]["reason"] == "duplicate request signature"


@pytest.mark.parametrize("failure", ["exception", "timeout"])
def test_model_error_keeps_partial_data_and_records_actual_invocations(monkeypatch, failure):
    original = CountingResearchModel._agenerate
    async def fail_second(self, messages, **kwargs):
        if self.calls:
            if failure == "timeout": raise TimeoutError
            raise RuntimeError("private model response forbidden")
        return await original(self, messages, **kwargs)
    monkeypatch.setattr(CountingResearchModel, "_agenerate", fail_second)
    async def price(ticker: str): return json.dumps({"ticker": ticker, "price": 100, "source": "mock"})
    tool = StructuredTool.from_function(coroutine=price, name="get_stock_price", description="Fixture")
    agent = agent_for([tool], [AIMessage(content="HIDDEN REASONING", tool_calls=[call()])])
    state = agent.run("private prompt", ticker="AAPL")
    result = mapped(agent, state)
    assert result.trace["agent_status"] == ("timeout" if failure == "timeout" else "error")
    assert result.trace["counts"]["model_invocations"] == 2
    assert result.report["key_metrics"]["price"] == 100
    assert all(secret not in json.dumps(result.trace) for secret in ("private prompt", "HIDDEN REASONING", "private model response"))


def test_assembly_failure_retains_execution_history(monkeypatch):
    async def price(ticker: str): return json.dumps({"ticker": ticker, "price": 100, "source": "mock"})
    tool = StructuredTool.from_function(coroutine=price, name="get_stock_price", description="Fixture")
    agent = agent_for([tool], [AIMessage(content="", tool_calls=[call()]), AIMessage(content="done")])
    def broken(*args, **kwargs): raise ValueError("sensitive assembly error")
    monkeypatch.setattr("app.graph.workflow.build_grounded_report", broken)
    result = mapped(agent, agent.run("Fixture", ticker="AAPL"))
    assert result.report is None and result.trace["counts"]["successful_tools"] == 1
    assert result.trace["termination_reason"] == "report_assembly_failed"
    assert "assembly_failed" in [e["event_type"] for e in result.trace["events"]]
    assert "sensitive assembly error" not in json.dumps(result.trace)


def test_trace_capture_failure_cannot_fail_report_or_claim_complete():
    class BrokenCollector(TraceCollector):
        def record(self, **kwargs):
            if kwargs["event_type"] == "tool_start": raise RuntimeError("capture failure")
            return super().record(**kwargs)
    tracer = BrokenCollector(detailed=True)
    agent = StockMindAgent(llm=build_demo_model("AAPL"), tools=build_tools(MockMarketDataProvider()), tracer=tracer)
    result = mapped(agent, agent.run("Fixture", ticker="AAPL"))
    assert result.agent_status == "finished" and result.report["key_metrics"]["price"] is not None
    assert result.trace["incomplete"]
    assert all(r["status"] != "linked" for r in result.trace["evidence"])


def test_sync_late_result_and_cancellation_do_not_mutate_closed_or_new_trace():
    started, release = threading.Event(), threading.Event()
    def price(ticker: str):
        started.set()
        assert release.wait(2), "test must release worker"
        return json.dumps({"ticker": ticker, "price": 999, "source": "mock"})
    tool = StructuredTool.from_function(func=price, name="get_stock_price", description="Fixture")
    agent = agent_for([tool], [AIMessage(content="", tool_calls=[call()])])
    async def exercise():
        task = asyncio.create_task(agent.arun("Fixture", ticker="AAPL"))
        assert await asyncio.to_thread(started.wait, 1)
        task.cancel()
        with pytest.raises(asyncio.CancelledError): await task
        assert agent.tracer.events[-1].event_type == "run_cancelled"
        snapshot = copy.deepcopy(agent.tracer.events)
        old_run = agent.tracer.run_id
        release.set()
        await asyncio.to_thread(lambda: None)
        assert agent.tracer.events == snapshot
        agent.tracer.start_run("Next run")
        record_trace(agent.tracer, run_id=old_run, event_type="tool_call", tool_output="late")
        assert len(agent.tracer.events) == 1
    try:
        asyncio.run(exercise())
    finally:
        release.set()


@pytest.mark.parametrize("key,value", [("run_id", "old"), ("ticker", "AMD"), ("execution_mode", "Real"), ("financial_provider", "yfinance")])
def test_trace_binding_cannot_cross_run_symbol_mode_provider(key, value):
    result = adapter.run_analysis(adapter.ResearchRequest("AAPL"))
    result.trace[key] = value
    assert current_trace(result) is None


def test_preflight_and_old_state_do_not_invent_a_run(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("STOCKMIND_LLM_PROVIDER", "openai")
    result = adapter.run_analysis(adapter.ResearchRequest("AAPL", "Real"), confirmed=True)
    assert result.trace is None and result.agent_status is None
    from tests.test_ui_adapter import state_for
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state_for(), [])
    assert result.trace is None


def test_deadline_and_iteration_limit_do_not_invent_model_invocations(monkeypatch):
    from app.graph.workflow import _make_agent_node, _make_tools_node
    from app.graph.state import create_initial_state
    tracer = TraceCollector(detailed=True)
    run_id = tracer.start_run("Fixture")
    state = create_initial_state("Fixture", ticker="AAPL", metadata={"trace_run_id": run_id})
    monkeypatch.setattr("app.graph.workflow._remaining_run_seconds", lambda state: 0.0)
    model = CountingResearchModel(responses=[])
    updated = asyncio.run(_make_agent_node(model, [], AgentConfig(), tracer)(state))
    assert updated["status"] == "timeout" and model.calls == 0
    assert not any(e.event_type == "model_start" for e in tracer.events)
    state["iteration_count"] = 1
    updated = asyncio.run(_make_agent_node(model, [], AgentConfig(max_iterations=1), tracer)(state))
    assert updated["status"] == "max_iterations" and model.calls == 0
    assert not any(e.event_type == "model_start" for e in tracer.events)


def test_run_timeout_of_started_tool_has_terminal_record_without_new_calls(monkeypatch):
    from app.graph.workflow import _make_tools_node
    from app.graph.state import create_initial_state
    remaining = [1.0]
    monkeypatch.setattr("app.graph.workflow._remaining_run_seconds", lambda state: remaining[0])
    invoked = []
    async def exhaust(*args):
        invoked.append(True)
        remaining[0] = 0
        raise TimeoutError
    monkeypatch.setattr("app.graph.workflow._ainvoke_tool_with_timeout", exhaust)
    async def price(ticker: str): raise AssertionError("Stub boundary handles this test")
    tool = StructuredTool.from_function(coroutine=price, name="get_stock_price", description="Fixture")
    tracer = TraceCollector(detailed=True)
    run_id = tracer.start_run("Fixture")
    state = create_initial_state("Fixture", ticker="AAPL", metadata={"trace_run_id": run_id})
    state["messages"] = [AIMessage(content="", tool_calls=[call()])]
    updates = asyncio.run(_make_tools_node([tool], AgentConfig(tool_retries=5), tracer)(state))
    assert updates["status"] == "timeout" and updates["observations"] == [] and len(invoked) == 1
    starts = [e for e in tracer.events if e.event_type == "tool_start"]
    terminals = [e for e in tracer.events if e.event_type == "tool_timeout"]
    assert len(starts) == len(terminals) == 1
    assert starts[0].execution_id == terminals[0].execution_id
    assert terminals[0].latency_ms is not None and terminals[0].error_category == "run_timeout"


def test_concurrent_completion_order_does_not_change_observation_execution_binding():
    async def exercise():
        second_done = asyncio.Event()
        async def price(ticker: str, slot: int):
            if slot == 1: await second_done.wait()
            else: second_done.set()
            return json.dumps({"ticker": ticker, "price": slot * 100, "source": "mock"})
        tool = StructuredTool.from_function(coroutine=price, name="get_stock_price", description="Fixture")
        agent = agent_for([tool], [AIMessage(content="", tool_calls=[call(slot=1), call(call_id="second", slot=2)]), AIMessage(content="done")])
        state = await agent.arun("Fixture", ticker="AAPL")
        terminal = [e for e in agent.tracer.events if e.event_type == "tool_call"]
        assert [e.tool_call_id for e in terminal] == ["second", "call-1"]
        result = mapped(agent, state)
        assert result.trace["evidence"][0]["tool_call_id"] == "call-1"
        assert result.trace["evidence"][0]["observation_ref"] == "observations[0]:get_stock_price"
        assert result.report["key_metrics"]["price"] == 100
    asyncio.run(exercise())


def test_ui_retains_trace_when_adapter_report_mapping_raises(monkeypatch):
    def broken(*a, **kw): raise ValueError("private mapping traceback")
    monkeypatch.setattr(adapter, "map_state", broken)
    result = adapter.run_analysis(adapter.ResearchRequest("AAPL"))
    assert result.status == "error" and result.report is None
    assert result.trace is not None and result.trace["counts"]["tool_attempts"] == 15
    assert "private mapping traceback" not in json.dumps(result.trace)


def test_missing_source_or_execution_link_is_not_filled_from_equal_values():
    async def price(ticker: str): return json.dumps({"ticker": ticker, "price": 100})
    tool = StructuredTool.from_function(coroutine=price, name="get_stock_price", description="Fixture")
    agent = agent_for([tool], [AIMessage(content="", tool_calls=[call()]), AIMessage(content="done")])
    state = agent.run("Fixture", ticker="AAPL")
    result = mapped(agent, state)
    assert result.trace["evidence"][0]["status"] == "unconfirmed"
    assert result.trace["evidence"][0]["observation_ref"] is None
    state["observations"][0].pop("execution_id")
    assert mapped(agent, state).trace["evidence"][0]["status"] == "unconfirmed"


def test_detail_mode_preserves_report_and_tool_behavior(monkeypatch):
    instant = datetime(2026, 12, 3, tzinfo=timezone.utc)
    class FixedDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return instant.astimezone(tz)
    monkeypatch.setattr("app.tools.providers.datetime", FixedDateTime)
    monkeypatch.setattr("app.tools.providers.utc_now", lambda: instant)
    monkeypatch.setattr("app.tools.base.utc_now", lambda: instant)
    outputs = []
    for detailed in (False, True):
        agent = StockMindAgent(llm=build_demo_model("AAPL"), tools=build_tools(MockMarketDataProvider()), tracer=TraceCollector(detailed=detailed))
        state = agent.run("Fixture", ticker="AAPL")
        outputs.append((state["final_output"].model_dump(exclude={"generated_at"}), state["status"], state["errors"],
                        [(o["tool"], o["args"], o["result"]) for o in state["observations"]]))
    assert outputs[0] == outputs[1]


def test_failed_execution_is_not_duplicated_as_another_request_rejection():
    async def price(ticker: str, slot: int):
        if slot == 1:
            raise RuntimeError("offline provider failure")
        return json.dumps({"ticker": ticker, "price": 102, "source": "mock"})
    tool = StructuredTool.from_function(coroutine=price, name="get_stock_price", description="Fixture")
    agent = agent_for([tool], [AIMessage(content="", tool_calls=[
        call(call_id="failed-request", slot=1), call(call_id="successful-request", slot=2)
    ]), AIMessage(content="done")])
    state = agent.run("Fixture", ticker="AAPL")
    trace = mapped(agent, state).trace
    assert len(trace["tools"]) == 2
    assert trace["counts"]["tool_attempts"] == 2
    assert trace["counts"]["failed_tools"] == trace["counts"]["successful_tools"] == 1
    assert trace["counts"]["rejected_requests"] == 0
    assert all(e["event_type"] != "tool_rejected" for e in trace["events"])
    failed, succeeded = trace["tools"]
    assert failed["tool_call_id"] == "failed-request" and failed["observation_ref"] is None
    assert succeeded["tool_call_id"] == "successful-request"
    assert succeeded["observation_ref"] == "observations[0]:get_stock_price"
    assert trace["evidence"][0]["execution_id"] == succeeded["execution_id"]
    assert state["final_output"].key_metrics["price"] == 102 and state["errors"]


@pytest.mark.parametrize("invalid_value", [float("nan"), float("inf"), True, "unverified value"])
def test_invalid_supplementary_metric_never_claims_verified_numeric_evidence(invalid_value):
    async def price(ticker: str):
        return json.dumps({"ticker": ticker, "price": 100, "source": "mock"})
    async def ma(ticker: str):
        return json.dumps({"metric": "moving_average", "inputs": {"ticker": ticker},
                           "value": invalid_value, "source": "mock"})
    tools = [StructuredTool.from_function(coroutine=price, name="get_stock_price", description="Fixture"),
             StructuredTool.from_function(coroutine=ma, name="calculate_ma", description="Fixture")]
    agent = agent_for(tools, [AIMessage(content="", tool_calls=[call(), call("calculate_ma", call_id="ma")]),
                              AIMessage(content="done")])
    result = mapped(agent, agent.run("Fixture", ticker="AAPL"))
    assert result.report["key_metrics"]["price"] == 100
    entry = next(e for e in result.trace["evidence"] if e["field"] == "tool.calculate_ma.value")
    assert entry["status"] == "unconfirmed" and entry["value"] is None
    assert entry["observation_ref"] == "observations[1]:calculate_ma"
    assert "finite numeric value" in entry["reason"]
    json.dumps(result.trace, allow_nan=False)
