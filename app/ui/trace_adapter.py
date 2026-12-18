"""Bounded current-run view of the existing opt-in TraceCollector.

No guessing joins from values/names/timestamps, fetching, persistence or model text.
"""
from __future__ import annotations

import json

from app.observability.safety import SafeProjection
from app.ui.formatting import finite_number


def _availability(output):
    if not isinstance(output, dict) or output.get("error_category") or "summary" in output:
        return "unconfirmed"
    if output.get("status") == "unavailable" or ("value" in output and output["value"] is None):
        return "unavailable"
    if "bar_count" in output:
        return "available" if output["bar_count"] else "unavailable"
    if "item_count" in output:
        return "available" if output["item_count"] else "unavailable"
    fields = ("price", "revenue", "net_income", "ebitda", "eps_diluted", "total_debt", "cash_and_equivalents", "free_cash_flow")
    present = [output[k] for k in fields if k in output]
    if present:
        return "available" if any(v is not None for v in present) else "unavailable"
    return "available" if "value" in output else "unconfirmed"


def build_trace(result, tracer, state, *, financial_provider, model_provider, model):
    """Freeze a safe copy; UI stores no collector or raw State/messages."""
    if tracer is None or not tracer.detailed or tracer.run_id is None:
        return None
    safe = SafeProjection()
    run_id = tracer.run_id
    linked_state = bool(state) and state.get("metadata", {}).get("trace_run_id") == run_id
    if result.run_id != run_id:
        return None  # Never rebind an existing result/history to a different run.
    events = [e.model_dump(mode="json") for e in tracer.events if e.run_id == run_id]
    tools = []
    by_execution = {}
    for event in events:
        kind, eid = event["event_type"], event.get("execution_id")
        if kind in {"tool_start", "tool_rejected", "tool_skipped", "tool_not_started"}:
            record = dict(execution_id=eid, tool_call_id=event.get("tool_call_id"), tool=event.get("tool_name"),
                sequence=event.get("sequence"), attempt=event.get("attempt"), attempted=kind == "tool_start",
                arguments=event.get("tool_input"), started_at=event["timestamp"] if kind == "tool_start" else None,
                finished_at=None, duration_ms=None, status="pending" if kind == "tool_start" else event.get("status"),
                error_category=event.get("error_category"), error_message=event.get("error"), reason=event.get("metadata"), result_summary=None, availability="unconfirmed",
                observation_ref=None, observation_status="unconfirmed", input_provenance=None)
            tools.append(record)
            if eid:
                by_execution[eid] = record
        elif eid in by_execution and kind in {"tool_call", "tool_timeout", "tool_cancelled"}:
            record = by_execution[eid]
            status = "completed" if kind == "tool_call" and not event["error"] else "failed"
            if kind == "tool_cancelled":
                status = "cancelled"
            elif event.get("error_category") in {"tool_timeout", "run_timeout"}:
                status = "timeout"
            elif event.get("error_category") == "invalid_arguments":
                status = "rejected"
            output = json.loads(event["tool_output"]) if event.get("tool_output") else None
            record.update(status=status, finished_at=event["timestamp"], duration_ms=event.get("latency_ms"),
                error_category=event.get("error_category"), error_message=event.get("error"), result_summary=output,
                availability=_availability(output) if status == "completed" else "unavailable")
        elif eid in by_execution and kind == "observation_recorded":
            by_execution[eid]["observation_ref"] = event.get("observation_ref")
        elif eid in by_execution and kind in {"observation_selected", "observation_rejected"}:
            by_execution[eid]["observation_status"] = event["status"]
    observations = state.get("observations", []) if linked_state else []
    audit = state.get("metadata", {}).get("report_evidence", {}) if linked_state else {}
    evidence = []

    def binding(meta):
        index = meta.get("index")
        if not isinstance(index, int) or index < 0 or index >= len(observations):
            return None, None
        obs = observations[index]
        ref = f"observations[{index}]:{obs.get('tool')}"
        record = by_execution.get(obs.get("execution_id"))
        if (obs.get("trace_run_id") != run_id or ref != meta.get("observation_ref") or record is None
            or record["observation_ref"] != ref or record["tool"] != obs.get("tool")
            or meta.get("execution_id") != obs.get("execution_id")):
            return None, None
        try:
            payload = json.loads(obs["result"])
            tickers = [(obs.get("args") or {}).get("ticker"), payload.get("ticker"), (payload.get("inputs") or {}).get("ticker")]
            if any(t is not None and str(t).strip().upper() not in {result.symbol, "MARKET"} for t in tickers):
                return None, None
            if payload.get("error") or not isinstance(payload.get("source"), str) or payload.get("source", "").strip().lower() in {"", "unknown", "unavailable"}:
                return None, None
        except (ValueError, TypeError, AttributeError, KeyError):
            return None, None
        return record, payload

    for tool, meta in audit.get("selected", {}).items():
        record, payload = binding(meta)
        if record is not None and result.report is not None:
            record["input_provenance"] = safe.bounded(payload.get("input_provenance"))
            record["validation"] = "Report consistency checked; assembler-selected observation. Not independent market verification."
    bindings = dict(audit.get("fields", {}))
    for tool, path in (("calculate_ma", "value"), ("calculate_macd", "value.macd"),
                       ("calculate_macd", "value.signal"), ("calculate_macd", "value.histogram"),
                       ("calculate_drawdown", "value.current_drawdown")):
        bindings[f"tool.{tool}.{path}"] = {**audit.get("selected", {}).get(tool, {}), "tool": tool, "payload_path": path}
    for field, meta in bindings.items():
        record, payload = binding(meta)
        value = None
        linked = record is not None and result.report is not None and not audit.get("assembly_failed")
        if linked:
            if field.startswith("key_metrics."):
                value = result.report.get("key_metrics", {}).get(field.split(".", 1)[1])
            else:
                value = payload
                for part in meta["payload_path"].split("."):
                    value = value.get(part) if isinstance(value, dict) else None
        numeric_value = finite_number(value)
        invalid_value = linked and value is not None and not numeric_value
        evidence.append(dict(field=field, value=value if linked and numeric_value else None,
            status="unconfirmed" if invalid_value or not linked else "linked" if numeric_value else "unavailable",
            observation_ref=meta.get("observation_ref") if linked else None,
            execution_id=record["execution_id"] if linked else None,
            tool_call_id=record["tool_call_id"] if linked else None,
            payload_path=meta.get("payload_path"), source=safe.clean(payload.get("source")) if linked else None,
            reason="Selected observation has no finite numeric value; not verified financial evidence" if invalid_value else
                "Actual assembler assignment and execution link; not a truth guarantee" if linked else
                "Missing verified report, selection or execution link"))
    ending = next((e for e in reversed(events) if e["event_type"] in {"run_end", "run_failed", "run_cancelled"}), None)
    reason = ending.get("final_status") if ending else "unavailable"
    if linked_state and state.get("status") == "timeout":
        from app.observability.safety import error_category
        reason = next((error_category(e) for e in reversed(state.get("errors", [])) if "timeout" in e.lower()), "timeout")
    if reason == "error" and any(e["event_type"] == "agent_step" and e.get("final_status") == "error" for e in events):
        reason = "llm_error"
    if linked_state and state.get("final_output") is not None and result.report is None:
        reason = "report_validation_failed"
    if audit.get("assembly_failed"):
        reason = "report_assembly_failed"
    counts = {"tool_attempts": sum(t["attempted"] for t in tools),
              "successful_tools": sum(t["status"] == "completed" for t in tools),
              "failed_tools": sum(t["status"] == "failed" for t in tools),
              "timed_out_tools": sum(t["status"] == "timeout" for t in tools),
              "rejected_requests": sum(t["status"] == "rejected" for t in tools),
              "skipped_requests": sum(t["status"] == "skipped" for t in tools),
              "unavailable_results": sum(t["status"] == "completed" and t["availability"] == "unavailable" for t in tools),
              "observation_count": len(observations) if linked_state else None,
              "selected_observations": sum(e["event_type"] == "observation_selected" for e in events),
              "rejected_observations": sum(e["event_type"] == "observation_rejected" for e in events),
              "model_invocations": sum(e["event_type"] == "model_start" for e in events),
              "provider_requests": None, "trace_events": len(events)}
    return dict(run_id=run_id, ticker=result.symbol, execution_mode=result.mode,
        financial_provider=financial_provider, model_provider=model_provider, model=safe.clean(model),
        started_at=tracer.started_at.isoformat() if tracer.started_at else None,
        finished_at=tracer.finished_at.isoformat() if tracer.finished_at else None,
        duration_ms=tracer.total_latency_ms() if tracer.finished_at else None,
        agent_status=result.agent_status or (ending.get("final_status") if ending else None),
        report_status=result.status, termination_reason=reason, counts=counts,
        incomplete=tracer.incomplete or safe.truncated or audit.get("incomplete", False) or not ending,
        dropped_events=tracer.dropped_events, events=events, tools=tools, evidence=evidence)


def current_trace(result):
    trace = result.trace
    if trace and (trace.get("run_id"), trace.get("ticker"), trace.get("execution_mode"), trace.get("financial_provider")) == (
        result.run_id, result.symbol, result.mode, result.financial_provider):
        return trace
    return None


def linked_input(result, source):
    trace = current_trace(result)
    if not trace or trace["incomplete"]:
        return None
    for record in trace["tools"]:
        if (record.get("observation_ref") == source.get("observation_ref") and record.get("tool") == source.get("tool")
            and record.get("validation") and record.get("input_provenance") == source.get("input_provenance")):
            provenance = record["input_provenance"]
            return provenance if isinstance(provenance, dict) and provenance.get("status") == "recorded" else None
    return None
