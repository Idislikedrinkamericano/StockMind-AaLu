"""Post-run presentation of bounded, sanitized execution records; no execution."""
import streamlit as st

from app.ui import components as c, formatting as f
from app.ui.trace_adapter import current_trace


def render(result):
    st.markdown("### Agent Execution")
    trace = current_trace(result)
    if trace is None:
        st.info("No bound execution trace. Preflight blocks do not start an Agent run; older results or trace capture failures may have no records.")
        return
    if trace["incomplete"]:
        st.warning("Execution record incomplete: capture failure, truncation or missing terminal event. Counts below cover retained records only.")
    if result.mode == "Demo":
        st.info("Scripted execution · Synthetic data · No autonomous LLM decisions · No external requests.")
    st.caption("Post-run execution record, not live monitoring. Model messages, private reasoning, tokens and costs are not displayed.")
    counts = trace["counts"]
    st.markdown(c.metric_grid([
        ("Agent Status", f.text(trace["agent_status"]), "Execution terminal state"),
        ("Report Status", f.text(trace["report_status"]), "Separate report completeness"),
        ("Tool Attempts", f.number(counts["tool_attempts"], 0), "Invocations, including schema validation and retries"),
        ("Successful Tools", f.number(counts["successful_tools"], 0), "Returned; not automatically valid evidence"),
        ("Failed / Timed Out", f"{counts['failed_tools']} / {counts['timed_out_tools']}", "Timeout does not prove the provider stopped"),
        ("Measured Run Duration", f.number(trace["duration_ms"], 2) + " ms" if trace["duration_ms"] is not None else "N/A", "Monotonic wall-clock; never summed tool time"),
    ]), unsafe_allow_html=True)
    st.markdown(c.table(["Run metadata", "Recorded value"], [
        ("Run ID", trace["run_id"]), ("Financial provider", trace["financial_provider"]),
        ("Model provider / identifier", f"{trace['model_provider']} / {trace['model']}"),
        ("Started / finished (UTC)", f"{trace['started_at']} / {trace['finished_at'] or 'N/A'}"),
        ("Model invocations", counts["model_invocations"]), ("Provider request count", "N/A — not instrumented"),
        ("Unavailable results", counts["unavailable_results"]), ("Observations recorded", counts["observation_count"]),
        ("Selected / rejected by assembler", f"{counts['selected_observations']} / {counts['rejected_observations']}"),
        ("Rejected / skipped requests", f"{counts['rejected_requests']} / {counts['skipped_requests']}"),
        ("Trace events / dropped", f"{counts['trace_events']} / {trace['dropped_events']}"),
    ], caption="Unavailable is a subset of returned tools, not an exception. Selection means the assembler selected an observation; it is not independent financial validation. Rejected requests can fail schema validation before a provider executes."), unsafe_allow_html=True)
    st.markdown("#### Actual Execution Timeline")
    rows = []
    for event in trace["events"]:
        rows.append({"Sequence": event["sequence"], "UTC": event["timestamp"], "Event": event["event_type"],
            "Tool": event.get("tool_name") or "N/A", "Status": event.get("status") or event.get("final_status") or
                ("failed" if event.get("error") else "completed" if event["event_type"] == "agent_step" else "N/A"),
            "Duration ms": f.number(event.get("latency_ms"), 3), "Observation": event.get("observation_ref") or "N/A",
            "Error category": event.get("error_category") or "N/A"})
    st.dataframe(rows, hide_index=True, width="stretch")
    st.caption("Sequence is collection order. Concurrent tools can finish out of request order. Observation storage/selection events occur at their actual later boundaries. Missing durations remain N/A.")
    st.markdown("#### Tool Call Inspector")
    for record in trace["tools"]:
        label = f"{record['sequence']} · {record['tool']} · {record['status']} · attempt {record['attempt'] or 'N/A'}"
        with st.expander(label):
            st.caption("Received result summaries are not automatically verified evidence. See observation selection and report evidence links.")
            st.json(record)
    st.markdown("#### Failure & Termination Summary")
    st.text("Termination reason: " + f.text(trace["termination_reason"]))
    failures = [{"event_id": e["event_id"], "type": e["event_type"], "category": e.get("error_category"),
                 "status": e.get("final_status") or e.get("status")} for e in trace["events"] if e.get("error")]
    if failures:
        st.json(failures)
    else:
        st.caption("No recorded error events. Missing financial fields can still make the report partial.")
    st.caption("Async waiting can be cancelled; an already-running synchronous provider request may continue. Late results are excluded from this closed run. END timeout checkpoint replay remains unsupported.")


def evidence(result):
    st.markdown("#### Report Metric Evidence")
    trace = current_trace(result)
    if trace is None:
        st.info("Evidence execution links unavailable: no bound trace. Existing report validation still applies.")
        return
    st.markdown(c.table(["Field", "Value", "Link status", "Observation", "Execution", "Source"],
        [(r["field"], r["value"], r["status"], r["observation_ref"], r["execution_id"], r["source"]) for r in trace["evidence"]],
        caption="Links come from actual assembler assignments and execution IDs. tool.* fields are sourced tool observations, not additional report schema fields. Unavailable values are not facts; linked does not prove provider truth."), unsafe_allow_html=True)
    with st.expander("Evidence links · structured details"):
        st.json(trace["evidence"])
    st.markdown("#### Financial Input Provenance")
    for record in trace["tools"]:
        if record.get("input_provenance"):
            with st.expander(f"{record['tool']} · {record['observation_ref']} · input provenance"):
                st.json(record["input_provenance"])
    st.caption("History provenance describes the data already acquired for that tool. Snapshot OHLCV, full-history Close and calculation-input Close hashes have different scopes. A hash is not a truth certificate; scalar tools do not retain bars for full replay. Missing currency, adjustment and volume units remain unknown. Provider request counts are unavailable.")
