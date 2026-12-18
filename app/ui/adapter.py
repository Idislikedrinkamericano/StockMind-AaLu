"""UI boundary: explicit execution, existing Agent, sanitized presentation data.

No Streamlit dependency, network activity on import, or global session/cache.
Configuration preflight and evidence checks reuse the existing smoke/evaluation
helpers; their runners and scoring criteria are not changed or invoked.
"""
from __future__ import annotations

import json
import math
import os
import re
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable, MutableMapping

from langsmith import tracing_context

from app.agents.react_agent import StockMindAgent
from app.evaluation.evaluator import evidence_checks
from app.evaluation.real_smoke import SmokeCase, SmokeConfig, preflight
from app.graph.workflow import AgentConfig
from app.models.demo import build_demo_model
from app.models.providers import get_chat_model
from app.observability.tracing import TraceCollector
from app.observability.safety import SafeProjection
from app.reporting.markdown import report_to_markdown
from app.schemas.report import StockResearchReport
from app.tools import build_tools, get_data_provider
from app.tools.providers import MockMarketDataProvider, normalize_stock_symbol
from app.ui.chart_data import ChartHistory, extract_history

DEMO_NOTICE = "Demo Mode — Offline sample data. Not live market data."
ERRORS = {
    "invalid_symbol": "Enter a US stock symbol or a supported six-digit Shanghai/Shenzhen A-share code (keep leading zeros).",
    "configuration": "Configuration missing or invalid. Check the selected provider, model, API key and time limits in the server environment.",
    "confirmation": "Confirm real requests and potential LLM charges before running this analysis.",
    "rate_limited": "The upstream provider is rate-limiting requests. No extra UI retry was started. Wait for the provider to recover; do not repeatedly click Run Analysis.",
    "provider_timeout": "A data tool timed out. Some requested data may be unavailable.",
    "timeout": "The Agent reached its LLM timeout or total deadline. The run did not complete normally.",
    "agent_error": "The Agent could not complete this run. Check the server configuration and service availability.",
    "provider_error": "A provider request failed or returned unavailable data. No replacement data was invented.",
    "report_error": "A valid, evidence-grounded report could not be produced. Unverified content has been withheld.",
    "max_iterations": "The Agent reached its iteration limit. This is an incomplete run.",
    "no_data": "No usable research data was obtained. This is not a successful analysis.",
    "demo_unavailable": "The offline Demo could not complete. No real services were used as a fallback.",
}


@dataclass(frozen=True)
class ResearchRequest:
    symbol: str
    mode: str = "Demo"
    financial_provider: str = "yfinance"


@dataclass
class AnalysisResult:
    symbol: str
    mode: str
    status: str  # UI label; agent_status preserves the original terminal status.
    agent_status: str | None = None
    messages: list[str] = field(default_factory=list)
    report: dict[str, Any] | None = None
    markdown: str = ""
    quote: dict[str, Any] = field(default_factory=dict)
    sources: list[dict[str, Any]] = field(default_factory=list)
    tool_calls: list[str] = field(default_factory=list)  # actual trace attempts, not requests
    technical: dict[str, Any] = field(default_factory=dict)  # presentation-only observed values/provenance
    run_id: str = field(default_factory=lambda: uuid.uuid4().hex)
    trace: dict[str, Any] | None = None
    financial_provider: str | None = None
    history: ChartHistory | None = None  # Bound to this result; never a shared cache.


def validate_symbol(value: str) -> str:
    return normalize_stock_symbol(value)[0]


def real_configuration(request: ResearchRequest) -> tuple[SmokeConfig | None, list[str]]:
    """Presence/format checks only; never instantiate a client or contact a service."""
    try:
        symbol = validate_symbol(request.symbol)
    except ValueError:
        return None, [ERRORS["invalid_symbol"]]
    try:
        config = SmokeConfig.from_environment(
            max_iterations=int(os.getenv("STOCKMIND_MAX_ITERATIONS") or 8),
            deadline=float(os.getenv("STOCKMIND_RUN_TIMEOUT_SECONDS") or 60),
            llm_timeout=float(os.getenv("STOCKMIND_LLM_TIMEOUT_SECONDS") or 20),
            tool_timeout=float(os.getenv("STOCKMIND_TOOL_TIMEOUT_SECONDS") or 15),
        )
        case = SmokeCase(case_id="web-research", ticker=symbol, query="Stock research",
                         financial_provider=request.financial_provider, required_tool_groups=[])
        reasons = preflight(case, config, execute_real=True)
        if not config.model.strip():
            reasons.append("Set a non-empty STOCKMIND_LLM_MODEL.")
        return config, reasons
    except (ValueError, TypeError):
        # Pydantic errors can contain supplied values: do not expose them.
        return None, [ERRORS["configuration"]]


def _error_kind(error: str) -> str:
    text = error.lower()
    if any(word in text for word in ("rate_limited", "ratelimit", "rate limit", "429")):
        return "rate_limited"
    if "tool_timeout" in text:
        return "provider_timeout"
    if "timeout" in text or "timed out" in text:
        return "timeout"
    if "assembly failed" in text:
        return "report_error"
    if any(word in text for word in ("request_failed", "empty_data", "invalid_data")):
        return "provider_error"
    return "agent_error"


def _sanitize(value: Any, errors: list[str] = ()) -> Any:
    """Never retain raw exception text or configured secrets in presentation state."""
    if isinstance(value, dict):
        return {_sanitize(k, errors): _sanitize(v, errors) for k, v in value.items()}
    if isinstance(value, list):
        return [_sanitize(v, errors) for v in value]
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if not isinstance(value, str):
        return value
    for error in sorted(errors, key=len, reverse=True):
        if error:
            value = value.replace(error, ERRORS[_error_kind(error)])
    # Error details also occur inside no-data reports when assembly itself failed.
    if any(marker in value for marker in ("Traceback (", "Grounded report assembly failed:")):
        return ERRORS["report_error"]
    for name, secret in os.environ.items():
        if secret and any(word in name.upper() for word in ("KEY", "TOKEN", "SECRET", "PASSWORD")):
            value = value.replace(secret, "[redacted]")
    value = re.sub(r"(?i)(?:https?://)[^\s<>\)]+", "[URL withheld]", value)
    value = re.sub(r"(?i)(bearer\s+|(?:api[_-]?key|token|password)\s*[=:]\s*)[^\s,;]+", r"\1[redacted]", value)
    value = re.sub(r"\bsk-[A-Za-z0-9_-]+", "[redacted]", value)
    return value


def _observed_payloads(state: dict, symbol: str) -> list[tuple[str, dict, str]]:
    """Read existing payloads with the same first-observation selection as the report."""
    selected = {}
    for index, obs in enumerate(state.get("observations", [])):
        try:
            payload = json.loads(obs.get("result", "{}"))
            if not isinstance(payload, dict) or not payload or payload.get("error"):
                continue
            tickers = [(obs.get("args") or {}).get("ticker"), payload.get("ticker"),
                       (payload.get("inputs") or {}).get("ticker")]
            if any(t is not None and str(t).strip().upper() not in (symbol, "MARKET") for t in tickers):
                continue
            selected.setdefault(obs["tool"], (payload, f"observations[{index}]:{obs['tool']}"))
        except (ValueError, TypeError, KeyError):
            continue
    return [(tool, payload, ref) for tool, (payload, ref) in selected.items()]


def map_state(request: ResearchRequest, state: dict, events: list) -> AnalysisResult:
    """Validate existing output, then map it. No analysis/metric calculation here."""
    symbol = validate_symbol(request.symbol)
    status = state.get("status")
    result = AnalysisResult(symbol, request.mode, "error", agent_status=status)
    result.financial_provider = "mock" if request.mode == "Demo" else request.financial_provider
    trace_run_id = state.get("metadata", {}).get("trace_run_id")
    if trace_run_id:
        result.run_id = trace_run_id
    if not all(evidence_checks(state, symbol).values()):
        result.messages = [ERRORS["report_error"]]
        return result
    report = state["final_output"]
    errors = [str(error) for error in state.get("errors", [])]
    if any("Grounded report assembly failed:" in item for item in report.uncertainty):
        result.messages = [ERRORS["report_error"]]
        return result
    kinds = list(dict.fromkeys(_error_kind(error) for error in errors))
    result.messages = [ERRORS[kind] for kind in kinds]
    payloads = _observed_payloads(state, symbol)
    if request.mode == "Real" and any("mock" in str(p.get("source", "")).lower() for _, p, _ in payloads):
        result.messages = [ERRORS["report_error"]]
        return result
    # Missing required research sections/metrics is partial, even if the graph finished.
    numeric = [v for v in report.key_metrics.values() if isinstance(v, (int, float)) and not isinstance(v, bool)]
    has_content = bool(numeric) or any(p.get("bars") or p.get("items") or p.get("value") is not None for _, p, _ in payloads)
    if status != "finished":
        result.status = "timeout" if status == "timeout" else "error"
        result.messages.append(ERRORS.get(status, ERRORS["agent_error"]))
    elif not has_content:
        result.status = "no_data"
        result.messages.append(ERRORS["no_data"])
    elif "rate_limited" in kinds:
        result.status = "restricted"
    elif errors or any(v is None for v in report.key_metrics.values()) or any(
        getattr(report, field).startswith(("Unavailable", "Not covered"))
        for field in ("market_analysis", "financial_analysis", "technical_analysis", "valuation_analysis", "news_analysis", "risk_analysis")
    ):
        result.status = "partial"
    else:
        result.status = "success"
    if "rate_limited" in kinds and status == "finished" and not has_content:
        result.status = "restricted"
    result.messages = list(dict.fromkeys(result.messages))
    result.report = _sanitize(report.model_dump(mode="json"), errors)
    safe_report = StockResearchReport.model_validate(result.report)
    result.markdown = report_to_markdown(safe_report)
    result.tool_calls = [event.tool_name for event in events if event.event_type == "tool_call"]
    for tool, payload, ref in payloads:
        provenance = {key: payload.get(key) for key in (
            "source", "timestamp", "as_of", "data_period", "period", "period_end", "note", "inputs", "ticker", "input_provenance")}
        provenance["input_provenance"] = SafeProjection().bounded(provenance.get("input_provenance"))
        result.sources.append(_sanitize({"tool": tool, "observation_ref": ref, **provenance}, errors))
        if tool == "get_stock_price":
            result.quote = _sanitize({key: payload.get(key) for key in (
                "currency", "source", "timestamp", "as_of", "data_period", "note")}, errors)
        metric_names = {"calculate_ma": "moving_average", "calculate_macd": "macd", "calculate_drawdown": "drawdown"}
        if tool in metric_names and payload.get("metric") == metric_names[tool] and payload.get("source"):
            result.technical[tool] = _sanitize({key: payload.get(key) for key in (
                "value", "inputs", "source", "timestamp", "note")}, errors)
    result.history = extract_history(
        _sanitize(state.get("observations", []), errors), symbol=symbol, mode=request.mode,
        provider="mock" if request.mode == "Demo" else request.financial_provider, run_id=result.run_id)
    return result


def run_analysis(request: ResearchRequest, *, confirmed: bool = False) -> AnalysisResult:
    """One explicit user submission. No UI retry and no Demo/Real fallback."""
    try:
        symbol = validate_symbol(request.symbol)
    except ValueError:
        return AnalysisResult("", request.mode, "invalid", messages=[ERRORS["invalid_symbol"]])
    request = ResearchRequest(symbol, request.mode, request.financial_provider)
    if request.mode not in {"Demo", "Real"}:
        return AnalysisResult(symbol, request.mode, "configuration", messages=[ERRORS["configuration"]])
    config = None
    if request.mode == "Real":
        config, reasons = real_configuration(request)
        if reasons:
            return AnalysisResult(symbol, "Real", "configuration", messages=reasons)
        if not confirmed:
            return AnalysisResult(symbol, "Real", "confirmation", messages=[ERRORS["confirmation"]])
    tracer = None
    state = {}
    try:
        with tracing_context(enabled=False):
            if request.mode == "Demo":
                llm = build_demo_model(symbol, "en")
                provider = MockMarketDataProvider()
                agent_config = AgentConfig(language="en", tool_retries=0)
            else:
                options = dict(max_retries=0, timeout=config.llm_timeout, max_tokens=config.max_output_tokens)
                base_url = ((os.getenv("OPENAI_API_BASE") or os.getenv("OPENAI_BASE_URL"))
                            if config.llm_provider == "openai" else os.getenv("ANTHROPIC_BASE_URL"))
                if base_url:
                    options["base_url"] = base_url
                llm = get_chat_model(config.llm_provider, config.model, **options)
                provider = get_data_provider(request.financial_provider)
                agent_config = AgentConfig(language="en", max_iterations=config.max_iterations,
                    llm_timeout_seconds=config.llm_timeout, run_timeout_seconds=config.deadline,
                    tool_timeout_seconds=config.tool_timeout, tool_retries=0, retry_jitter=0)
            tracer = TraceCollector(detailed=True)  # No disk logging, even with STOCKMIND_TRACE_DIR set.
            agent = StockMindAgent(llm=llm, tools=build_tools(provider), config=agent_config,
                                   language="en", tracer=tracer, checkpointer="memory")
            state = agent.run(
                f"Research {symbol}: price and recent history, technical indicators, available financials, "
                "valuation and risks. Cite sources and disclose missing data and periods. Do not guess.",
                ticker=symbol,
            )
            result = map_state(request, state, tracer.events)
            _attach_trace(result, tracer, state, request, config)
            return result
    except Exception as exc:
        kind = _error_kind(f"{type(exc).__name__}: {exc}")
        if request.mode == "Demo":
            kind = "demo_unavailable"
        result = AnalysisResult(symbol, request.mode, "error", messages=[ERRORS[kind]])
        if tracer is not None and tracer.run_id:
            result.run_id = tracer.run_id
            result.agent_status = state.get("status", "error")
            result.financial_provider = "mock" if request.mode == "Demo" else request.financial_provider
            _attach_trace(result, tracer, state, request, config)
        return result


def _attach_trace(result, tracer, state, request, config):
    from app.ui.trace_adapter import build_trace
    try:
        result.trace = build_trace(result, tracer, state,
            financial_provider="mock" if request.mode == "Demo" else request.financial_provider,
            model_provider="scripted" if request.mode == "Demo" else config.llm_provider,
            model="ScriptedReActDemoModel" if request.mode == "Demo" else config.model)
    except Exception:
        result.messages.append("Execution trace unavailable: observability processing failed; the report is unchanged.")


def execute_once(session: MutableMapping, submission_id: str, request: ResearchRequest, *,
                 confirmed: bool = False, runner: Callable = run_analysis) -> AnalysisResult | None:
    """Consume a submission before running it. Session-local; never an Agent cache."""
    if session.get("busy") or session.get("submission_id") == submission_id:
        return session.get("result")
    session.update(submission_id=submission_id, result=None, busy=True)
    try:
        result = runner(request, confirmed=confirmed)
        session["result"] = result
        return result
    finally:
        session["busy"] = False
