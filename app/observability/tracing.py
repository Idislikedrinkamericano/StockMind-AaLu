"""Lightweight tracing for observability.

Every run gets a ``run_id`` and records structured events (agent steps, tool
calls, finalisation, errors) with latency and token usage. Events are kept
in-memory for a human-readable summary and optionally appended to JSONL on disk.
"""

from __future__ import annotations

import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from app.observability.cost import estimate_cost_usd, token_counts
from app.observability.safety import SafeProjection, error_category


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class TraceEvent(BaseModel):
    run_id: str
    event_id: str | None = None
    sequence: int | None = None
    status: str | None = None
    tool_call_id: str | None = None
    execution_id: str | None = None
    attempt: int | None = None
    observation_ref: str | None = None
    error_category: str | None = None
    metadata: dict[str, Any] | None = None
    timestamp: datetime = Field(default_factory=_utc_now)
    event_type: str
    agent_step: int | None = None
    tool_name: str | None = None
    tool_input: dict[str, Any] | None = None
    tool_output: str | None = None
    latency_ms: float | None = None
    token_usage: dict[str, Any] | None = None
    error: str | None = None
    final_status: str | None = None


class TraceCollector:
    """Collects trace events for a run and can render a summary."""

    def __init__(self, log_dir: str | Path | None = None, model: str | None = None, *, detailed: bool = False, max_events: int = 512) -> None:
        self.detailed = detailed  # UI opts in; legacy CLI/Evaluation event contracts remain.
        self.max_events = max_events
        self.incomplete = False
        self.dropped_events = 0
        self._sequence = 0
        self._closed = False
        self._run_finished_at = None
        self.started_at = None
        self.finished_at = None
        self.projection = SafeProjection() if detailed else None
        self.events: list[TraceEvent] = []
        self.run_id: str | None = None
        self._run_started_at: float | None = None
        self.log_dir = Path(log_dir) if log_dir else None
        self.model = model
        self.total_input_tokens = 0
        self.total_output_tokens = 0

    def start_run(self, user_query: str) -> str:
        self.run_id = uuid.uuid4().hex[:12]
        self._run_started_at = time.perf_counter()
        self.started_at = _utc_now()
        self.finished_at = None
        self._run_finished_at = None
        self._closed = False
        self._sequence = 0
        self.incomplete = False
        self.dropped_events = 0
        if self.detailed:
            self.projection = SafeProjection()
        self.events = []
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        record_trace(self, event_type="run_start", tool_input=None if self.detailed else {"user_query": user_query}, status="started")
        return self.run_id

    def record(self, **kwargs) -> None:
        try:
            self._record(**kwargs)
        except Exception:
            self.incomplete = True

    def close(self, expected_run_id=None):
        if expected_run_id is not None and expected_run_id != self.run_id:
            return
        if not self._closed:
            self._run_finished_at = time.perf_counter()
            self.finished_at = _utc_now()
            self._closed = True

    def _record(
        self,
        *,
        event_type: str,
        agent_step: int | None = None,
        tool_name: str | None = None,
        tool_input: dict[str, Any] | None = None,
        tool_output: str | None = None,
        latency_ms: float | None = None,
        token_usage: dict[str, Any] | None = None,
        error: str | None = None,
        final_status: str | None = None,
        run_id: str | None = None,
        status: str | None = None,
        tool_call_id: str | None = None,
        execution_id: str | None = None,
        attempt: int | None = None,
        observation_ref: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        if self.run_id is None:
            raise RuntimeError("TraceCollector.start_run() must be called before record()")
        if self._closed or (run_id is not None and run_id != self.run_id):
            return  # Late completions cannot mutate a closed or different run.
        self._sequence += 1
        if self.detailed and len(self.events) >= self.max_events:
            self.incomplete = True
            self.dropped_events += 1
            if event_type in {"run_end", "run_failed", "run_cancelled"}:
                self.close()
            return
        category = error_category(error)
        if self.detailed:
            event_type = self.projection.text(event_type)
            status = self.projection.text(status) if status else None
            final_status = self.projection.text(final_status) if final_status else None
            execution_id = self.projection.text(execution_id) if execution_id else None
            observation_ref = self.projection.text(observation_ref) if observation_ref else None
            tool_input = self.projection.arguments(tool_input) if tool_input is not None else None
            tool_output = self.projection.result(tool_output)
            error = f"{category}: details withheld" if category else None
            tool_name = self.projection.text(tool_name) if tool_name else None
            tool_call_id = self.projection.text(tool_call_id) if tool_call_id else None
            metadata = self.projection.bounded(metadata) if metadata else None
            # Raw usage structures can contain provider response metadata. UI
            # does not record them or make token/cost claims in this release.
            token_usage = None
            self.incomplete |= self.projection.truncated
        event = TraceEvent(
            timestamp=_utc_now(),
            event_id=f"{self.run_id}:event:{self._sequence}" if self.detailed else None,
            sequence=self._sequence if self.detailed else None,
            status=status if self.detailed else None,
            tool_call_id=tool_call_id if self.detailed else None,
            execution_id=execution_id if self.detailed else None,
            attempt=attempt if self.detailed else None,
            observation_ref=observation_ref if self.detailed else None,
            metadata=metadata if self.detailed else None,
            error_category=category if self.detailed else None,
            run_id=self.run_id,
            event_type=event_type,
            agent_step=agent_step,
            tool_name=tool_name,
            tool_input=tool_input,
            tool_output=tool_output,
            latency_ms=latency_ms,
            token_usage=token_usage,
            error=error,
            final_status=final_status,
        )
        input_tokens, output_tokens = token_counts(token_usage)
        self.total_input_tokens += input_tokens
        self.total_output_tokens += output_tokens
        self.events.append(event)
        if event_type in {"run_end", "run_failed", "run_cancelled"}:
            self.close()
        self._write_jsonl(event)

    def total_latency_ms(self) -> float:
        if self._run_started_at is None:
            return 0.0
        return ((self._run_finished_at if self._run_finished_at is not None else time.perf_counter()) - self._run_started_at) * 1000.0

    def summarize(self) -> str:
        """Render a human-readable run summary, mirroring the target format."""
        if not self.events:
            return "No trace events recorded."

        lines = [f"Run #{self.run_id}", ""]
        lines.append(f"Total latency: {self.total_latency_ms() / 1000.0:.2f}s")
        if self.detailed:
            lines.append("Token usage/cost: unavailable in bounded trace mode")
        else:
            lines.append(
                f"Tokens: {self.total_input_tokens + self.total_output_tokens} "
                f"(in {self.total_input_tokens} / out {self.total_output_tokens})"
            )
            cost = estimate_cost_usd(
                self.model, self.total_input_tokens, self.total_output_tokens
            )
            lines.append(f"Estimated cost: ${cost:.6f}")
        lines.append("")
        lines.append("Steps:")
        index = 1
        for event in self.events:
            if event.event_type == "agent_step":
                label = "llm_reason"
            elif event.event_type == "tool_call":
                label = event.tool_name or "tool"
            elif event.event_type == "tool_skipped":
                label = f"skip_duplicate ({event.tool_name})"
            elif event.event_type == "tool_result":
                continue
            elif event.event_type == "finalize":
                label = "report_assembly"
            elif event.event_type == "run_end":
                label = f"run_end (status={event.final_status})"
            else:
                continue
            latency = f"  {event.latency_ms / 1000.0:.2f}s" if event.latency_ms is not None else ""
            lines.append(f"{index}. {label:<26}{latency}")
            index += 1
        seen_errors = set()
        error_lines = []
        for event in self.events:
            if not event.error:
                continue
            key = (event.tool_name, event.error)
            if key in seen_errors:
                continue
            seen_errors.add(key)
            error_lines.append(f"  - {event.tool_name or event.event_type}: {event.error}")
        if error_lines:
            lines.append("")
            lines.append("Errors:")
            lines.extend(error_lines)
        return "\n".join(lines)

    def _write_jsonl(self, event: TraceEvent) -> None:
        if self.log_dir is None:
            return
        self.log_dir.mkdir(parents=True, exist_ok=True)
        path = self.log_dir / f"trace_{self.run_id}.jsonl"
        with path.open("a", encoding="utf-8") as fh:
            fh.write(event.model_dump_json() + "\n")


def record_trace(tracer, *, detail=False, **kwargs):
    """Instrumentation must not change report/exception/cancellation semantics."""
    if detail and not tracer.detailed:
        return
    try:
        tracer.record(**kwargs)
    except Exception:
        tracer.incomplete = True
