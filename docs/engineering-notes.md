# StockMind Engineering Notes

[简体中文](engineering-notes.zh-CN.md) · [Project home](../README.md)

This page keeps contributor-oriented implementation details out of the project
home page.

## Agent Observability & Evidence Chain (P4-B3)

Started 2026-12-03; recovered and validated 2026-12-18. Baseline `e9c8574` on `main` was clean: P4-B2 and P4-B2.1 were committed.
This section supersedes the earlier *current* provenance/UI limitations; the older
sections and development log retain their historical results. No live financial
API or paid model was used. Browser interaction tools were unavailable.

### Existing capability audit and minimal changes

The existing `TraceCollector` already recorded run start/end, completed model
steps, tool attempts/results, duplicate skips and Finalize, with UTC timestamps,
monotonic latency and optional JSONL. It lacked operation starts, per-attempt
execution IDs, observation joins and input histories. `total_latency_ms()` also
continued growing after completion. State contained observations and errors;
report validation compared the deterministic report with its source observations.
The UI previously kept only tool names, and scalar inputs had no retained hashes.

The same collector now has an opt-in `detailed=True` profile, used by Streamlit.
Legacy CLI/Gradio/Evaluation event order and attempt-count semantics remain;
new start/selection events are not added to the legacy profile. The bounded UI
profile is not a second tracing backend. It does not load a SaaS client, write
trace files or add dependencies. Legacy optional raw logging is not retroactively
redacted by this profile and is not exported to the new workspace.

Necessary core edits are instrumentation at existing boundaries, optional
assembler audit output, additive tool result provenance and end-time freezing.
Routing, retries, deadlines, financial formulas and report Schema are unchanged.
Trace capture failures set `incomplete` and do not change the report or swallow
`CancelledError`. Legacy and detailed modes are compared with fixed clocks to
verify identical reports, tool results and termination behavior.

### Lifecycle, IDs, events and timing

`StockMindAgent.arun` starts the collector. Detailed runs put its actual ID in
`metadata.trace_run_id`; the UI result/chart share that ID. Event IDs and sequence
numbers are allocated when recording. Each actual scheduled request gets a
run/step/ordinal execution key; retries get separate attempt suffixes, independent
of model tool-call IDs (which can repeat). Concurrent completion order is retained,
while observations remain in the workflow's existing request order. The workflow
writes the successful attempt ID and original call ID into that observation.

Recorded boundaries: `run_start`; `model_start` and existing `agent_step` completion/
error; `tool_start` and `tool_call` completion/error; actual timeout/cancellation;
`tool_rejected`, `tool_skipped`, `tool_not_started`; `observation_recorded` after
collection; `assembly_start`; `observation_selected/rejected` inside the existing
assembler selector; optional `assembly_failed`; `finalize`; `run_end`, `run_failed`
or `run_cancelled`. No model text, inferred thoughts or fabricated planning steps.
A selection event is **assembler selection**, not independent market validation.
The UI subsequently applies the existing report consistency gate before exposing
verified report links. A rejected or incomplete link stays unconfirmed.

Durations use `perf_counter`; UTC timestamps mark actual recording boundaries.
Run duration freezes when the collector closes, not at rendering. Concurrent tool
latencies are never summed into run wall-clock time. Starts/rejections without
measured durations display N/A. Model calls are counted from explicit starts,
not from event totals or iteration limits. Missing-key preflight creates no run.

Closed collectors reject late writes. Expected run IDs reject writes/close calls
from an older run after reuse. Sync provider work running in an executor cannot
necessarily be forcibly stopped after timeout/cancellation; its late return cannot
be stored by the cancelled await or attached to a new run. No new provider request
is made to reconstruct a trace. Finished END timeout checkpoints remain unsupported.
This release is post-run inspection, not streaming, recovery UI or trace persistence.

### Evidence chain and input provenance

The assembler's optional audit records the exact chosen observation index at the
assignment boundary. `metadata.report_evidence` contains those selection references
and explicit metric/payload-path assignments. It does not alter the report Schema.
The UI links only matching run IDs, observation references and execution IDs, and
requires the existing verified report plus ticker/source checks. No joins by equal
numbers, similar names or nearby timestamps. Legacy state without IDs remains
unconfirmed. `tool.*` evidence entries for MA/MACD/current drawdown are existing tool
observations, not newly invented report fields. Missing metrics stay unavailable.
Financial/valuation input provenance reuses existing source/period metadata.

The five historical scalar tools attach provenance to the result from the history
already fetched. It contains actual ticker/source, requested and returned periods,
requested/observed frequency, observed dates/count, retrieval time, calculation,
parameters, consumed field, input extent and hashes. Currency/adjustment/volume
units are absent from the current historical contract and remain unknown.
No bars are copied into scalar provenance. A capture problem returns unavailable
provenance without changing the computed value or issuing another request.

The old chart hash function moved to `app/tools/provenance.py`; the UI re-exports
it. `stockmind-history-v1` preserves P4-B2.1 SHA-256 bytes: compact sorted-key JSON
in input order, excluding retrieval time. Three scopes are explicitly separate:

- `ordered-date-OHLCV`: full acquired snapshot (`snapshot_sha256`).
- `ordered-date-close-full-history`: complete acquired Date/Close (`history_close_sha256`).
- `ordered-date-close-calculation-input`: actually consumed Date/Close (`input_sha256`).

MA20 consumes the last 20 closes of its 3mo acquisition; RSI14, MACD 12/26/9,
volatility and drawdown consume their full history. The chart computes before
cropping, so display range changes never change its full-history hashes. Tools
keep provider input order; the chart's existing validation sorts its own dates.
Metadata identity/source/algorithm/scope/parameters and a verified execution link
must match before the UI confirms matching Close inputs. Equal Close hashes do
not assert equal OHLCV snapshots. Different 1y report and 6mo chart drawdown bases
remain explicit. Hashes identify data; they do not certify truth or enable complete
replay when the underlying scalar bars were not retained.

### UI, classification, security and limits

Seventh tab **Agent Execution**: run summary, ordered timeline, per-attempt Tool
Inspector and failure/termination summary. **Sources & Evidence** adds metric
links and input provenance. Failure without a valid report still displays its
current execution record. Preflight blocks show no fake run/timeline. Labels are
English, using native Streamlit widgets and existing escaped dark-theme components.

Counts use retained events: tool attempts are invocation starts, including schema
validation and retries; success means a returned result, not accepted evidence.
Unavailable is a subset of returned tools, not an exception. Failed, timed-out,
rejected and skipped are distinct. Assembly-selected/rejected observations are
separate from report consistency validation. Provider requests are **N/A**, not
inferred from tools. Agent status and report completeness are independent. No token
or cost claim is made by this UI profile.

Detailed collection allowlists arguments and result summary fields; free queries,
model prompts/responses/reasoning, headers and full Provider payloads are omitted.
Nested sensitive fields, configured secrets, credential URLs and sensitive paths
are removed/redacted before storage/JSONL in detailed mode; raw errors become
fixed categories. Unknown argument fields are counted as omitted. Defense-in-depth
redaction also applies at the UI adapter. Dynamic HTML uses existing escaping.
Limits: 512 events, 240-character strings, 40 list entries, 48 dictionary entries,
6 nesting levels, 8,192-character projected payloads and a 2,000,000-character
result inspection limit. Overflow/capture failure is disclosed as incomplete;
retained counts are not claimed to be complete. Large bars/news bodies are replaced
by counts. No persistent store, global collector, cross-session cache or new service.

The adapter freezes a plain JSON-compatible copy; it never stores raw State,
messages or the collector in Session State. Ticker/mode/provider/run/result binding
is checked before display. New submissions clear the old result/trace; failed new
runs cannot show previous success. Rerun, tabs, expanders and chart ranges issue no
research requests. The existing explicit Real confirmation and key checks remain.

### Actual verification

Final validation was performed on **2026-12-18 in the actual Downloads repository**,
using its existing Python 3.12.8 environment (pytest 9.2.0, Streamlit 1.67.0,
Plotly 6.9.0); no dependencies were installed. The interrupted temporary files had
vanished, leaving only a virtualenv link. The original 30 file-edit blocks were
recovered from this session's 25 public tool calls, preserving the implementation,
original prompt, failure history and all 280,401 bytes of the old log prefix.
The recovered patch matched the prior 173,523-byte size; all 26 files were checked
against the work copy after synchronization. No unrelated baseline file changed.

Recovery review found and fixed two trace-only issues, with failing regressions
before each fix: an executed tool failure was also emitted as a request rejection
using the last request ID; invalid supplementary scalar evidence could be labelled
linked after becoming null. The duplicate event was removed without changing error
handling, and numeric evidence now uses the existing finite-number presentation
check. NaN/Inf/booleans/non-numbers are unconfirmed, with their actual reference
retained for audit; ordinary missing values stay unavailable.

| Actual repository verification | Actual result |
| --- | --- |
| Recovered implementation, Agent/Tools/Providers/Reporting/UI targeted suite | 543 passed, 27.30 s |
| New duplicate-rejection regression, before fix | 1 failed, 0.48 s |
| Targeted suite after duplicate-event fix | 544 passed, 20.62 s |
| First complete suite | 709 passed, 39.69 s |
| Invalid supplementary evidence regressions, before fix | 4 failed, 31 deselected, 0.61 s |
| Final Trace / provenance / trace AppTest files | 59 passed, 6.60 s |
| Final complete suite | **713 passed, 0 failed, 0 skipped**, 41.03 s |
| `compileall -q app tests web` | Exit 0 |
| `git diff --check` | Exit 0; no whitespace errors |
| Streamlit loopback launch, health and index | HTTP 200 / 200; health body `ok` |

The original work-copy failures (3 UI assertions and 1 unfrozen Mock-news clock)
and their fixes remain in the Codex log. The first loopback launch was blocked by
sandbox socket permissions; an approved local launch succeeded. A diagnostic
reader initially assumed every provenance object described history and raised
`KeyError: requested_period`; filtering to the five historical tools read the saved
result successfully, without another Agent or Provider call. These were acceptance
harness/environment issues, not hidden pytest passes or production fixes.

Commands (all from the actual repository; detailed targeted commands in the log):

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_observability.py tests/test_input_provenance.py tests/test_streamlit_trace.py -v -p no:cacheprovider
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -v -p no:cacheprovider
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p4b3-benchmark
PYTHONPYCACHEPREFIX=/tmp/stockmind-p4b3-pycache .venv/bin/python -m compileall -q app tests web
git diff --check
```

Benchmark ran **once**, finishing `completed_with_unsupported`: P2-A completion
12/12, grounding 12/12 and macro precision/recall/F1 1.0; P2-B 11 pass / 0 fail /
1 unsupported, safe termination 10/10, recovery 7/8, safety violations 0.
Unsupported terminal-checkpoint recovery remains in the recovery denominator.
JSON/Markdown are under `/tmp/stockmind-p4b3-benchmark/`; they are local temporary
artifacts, not committed. No intermittent failure occurred in this run. This does
not establish the cause or resolution of previous flakiness, or a performance
budget for detailed tracing. Evaluation uses the legacy event profile; detailed
trace behavior is covered separately by the workflow/UI tests and Demo below.

**Fresh AAPL Demo acceptance:** run `9f7e5ed483a3`, measured **37.348833 ms**,
Agent `finished`, report `partial`, termination `finished`. Recorded 15 attempts,
15 returned tools, 0 failures/timeouts/rejections/skips, 1 unavailable result (DCF),
15 observations, 15 assembler selections, 0 assembler rejections and 74 events.
Five model invocations were the **Scripted Demo**, not paid/autonomous model calls.
Provider request count remains N/A. The temporary acceptance harness blocked real
model/provider factories and socket connections. It observed six Mock history
acquisitions; consistency rendering made no additional acquisition.

Actual request-start order:
`get_historical_prices → search_company_news → get_stock_price → get_income_statement
→ get_cash_flow → get_balance_sheet → calculate_pe → calculate_ev_ebitda
→ calculate_fcf_yield → calculate_dcf → calculate_ma → calculate_rsi → calculate_macd
→ calculate_volatility → calculate_drawdown`.
Concurrent completion order is retained separately in the timeline.

| Historical tool | Request | Acquired dates / bars | Consumed Close input |
| --- | --- | --- | --- |
| MA20 | 3mo | 2026-09-20–2026-12-18 / 90 | 2026-11-29–2026-12-18 / 20 |
| RSI14 | 6mo | 2026-06-22–2026-12-18 / 180 | All 180 |
| MACD | 6mo | 2026-06-22–2026-12-18 / 180 | All 180 |
| Annualized volatility | 1y | 2025-12-19–2026-12-18 / 365 | All 365 |
| Drawdown | 1y | 2025-12-19–2026-12-18 / 365 | All 365 |

These are synthetic Mock dates/data, frequency 1d; currency, adjustment and volume
units remain unknown. Parameters and all three full fingerprints are saved in
`/tmp/stockmind-p4b3-demo/trace.json` and `summary.json`, alongside `report.json` and
`report.md`. These temporary artifacts may expire; this document preserves the
acceptance summary. Price links to `observations[2]:get_stock_price` and execution
`9f7e5ed483a3:step:2:request:0:attempt:1`; maximum drawdown links to
`observations[14]:calculate_drawdown` and `9f7e5ed483a3:step:4:request:4:attempt:1`.
All five existing report-evidence checks passed. Report maximum drawdown is
29.9275% over 1y, versus chart magnitude 26.4423% over 6mo; they remain distinct.
MA's last 20 Close inputs and RSI/MACD Close histories match this run's chart
inputs; that does not establish Real-provider snapshot consistency.

Compatibility: optional TraceEvent fields and detailed observation metadata are
additive; the five tool results also add `input_provenance`. External consumers
that reject unknown JSON fields may need adjustment. The report Schema, Providers,
financial formulas, tool windows, dependencies, Evaluation scoring and timeouts
were not changed. Legacy optional raw logs are not covered by the new UI profile.
Bounded hashing/projection adds CPU/memory work; no real-provider latency, load,
or paid-model performance claim has been verified. HTTP/AppTest success is **not**
browser visual acceptance; responsive layout and new-view interactions await review.

Known limits: no real LLM E2E/P3-E or live A-share historical acceptance; no browser
visual acceptance for the new views; no underlying provider request count; no
independent authenticity/replay guarantee; no streaming or historical trace store.
Existing intermittent Benchmark timeout cause is unconfirmed; budgets/scoring
are unchanged. END timeout checkpoint replay is unsupported. No P4-C/P5/deployment.

Manual review: start with `python -m streamlit run app/ui/streamlit_app.py`; run AAPL
Demo, inspect the seventh tab, separate finished/partial statuses, real call IDs,
counts, timeline, tool expanders and evidence/provenance. Verify 1y versus 6mo risk
bases, clear-on-input changes, no extra runs on interaction, missing-key Real block,
narrow-screen scrolling and dark-theme readability. No paid request is required.

## Chart & Report Consistency Audit (P4-B2.1)

2026-11-30: retained all 15 uncommitted P4-B2 files (SHA-256 matched the previous
sync manifest). Changes are limited to UI provenance/basis disclosure, tests and
these documents. No Agent, provider, formula, report schema/assembler, evaluation
score, timeout budget or dependency changed in this audit.

### Finding and evidence

The user reported successful browser rendering of AAPL Demo candles, volume,
MA20, drawdown, dark theme, Mock labels and the no-key Real block. Their screenshot
showed report maximum drawdown 29.93%, versus a curve visually near −26.5%.
The screenshot estimate was not treated as an exact value or a calculation bug.
An instrumented **offline existing Demo Agent run**, with socket connections
forbidden, measured **29.9275%** in the report and **−26.4423350196%** at the chart
minimum. State finished; UI partial because unavailable fields, including DCF,
remain unavailable. There were no run errors.

This is a **window difference plus insufficiently explicit UI disclosure**, not
a formula error: the risk tool requests **1y / 365 calendar bars**, while the
chart consumes the explicit **6mo / 180-bar history observation**. The 1y worst
segment is 2026-01-08 Close 160.02 → 2026-03-18 Close 112.13, outside the chart's
acquired range. The 6mo worst segment is 2026-06-16 Close 175.93 → 2026-09-11 Close
129.41. Both algorithms use Close and a running peak; the tool reports positive
maximum/current magnitudes rounded to six decimals, the chart negative unrounded
fractions. Applying both to **the same recorded input** agrees within 0.0000005
absolute fractional units. No number was overwritten to force agreement.

### All history requests in that run

All six requests: AAPL, Mock provider, source `mock`, frequency `1d`. Currency,
adjustment and volume unit are **unknown** in historical results. Technical
observations identify their source as `computed from mock data`. References below
are real indices in this run's State observations, not fabricated provider IDs.
The instrumented audit captured internal tool inputs; production State retains
only the explicit history tool's bars, not the internal histories of scalar tools.

| Tool | Observation index | Requested period | Actual dates (inclusive) | Bars | First / last Close | Fingerprint |
| --- | --- | --- | --- | ---: | --- | --- |
| get_historical_prices | 0 | 6mo | 2026-06-04 – 2026-11-30 | 180 | 163.11 / 138.61 | H6 |
| calculate_ma | 10 | 3mo | 2026-09-02 – 2026-11-30 | 90 | 137.20 / 138.61 | H3 |
| calculate_rsi | 11 | 6mo | 2026-06-04 – 2026-11-30 | 180 | 163.11 / 138.61 | H6 |
| calculate_macd | 12 | 6mo | 2026-06-04 – 2026-11-30 | 180 | 163.11 / 138.61 | H6 |
| calculate_volatility | 13 | 1y | 2025-12-01 – 2026-11-30 | 365 | 140.25 / 138.61 | H1 |
| calculate_drawdown | 14 | 1y | 2025-12-01 – 2026-11-30 | 365 | 140.25 / 138.61 | H1 |

Normalized historical data SHA-256 (date/open/high/low/close/volume, date-sorted
bars, compact sorted-key JSON, no retrieval timestamp):

- H6: `c1f299e7a2777703eae2d0c2add8c6834db0bb847d9819bf2cf0ce59d1b789d3`
- H3: `fada626f1225b1c74c8ca0c0adbf1f5c0bbbfef0910f285c4c8d178d8861a91a`
- H1: `85c3782246ca782ab50f483bb9d2d2d47a22907ab890a3f2e53887ab0e02740e`

Date/Close-only SHA-256 (compact JSON `[[date, float(close)], ...]`):

- H6: `85c0993ef99a118cfc7c81565ce2f92847142cc380cfae5b698d541cb8c5d073`
- H3: `e232ce832ea68976c79e111041bb20d2f5b8c3417af813ad7489f6c2f5d18a9f`
- H1: `3266b556a19007942d161070abc0a57c9c6f7233f69287510bac2c5d0fd783fb`

Repeated requests with the same ticker/period/interval/seed on the same UTC day
returned identical bars; RNG is re-created per request. Calls in other orders or
for other symbols do not advance shared random state. Dates shift with UTC day.
Overlapping **closes** across periods align; OHLC/volume may differ because the
period changes the RNG cursor before those values are generated. Do not merge
these independent Mock observations or generalize this property to live data.
No Mock determinism fix was needed.

### Metric comparison (full acquired chart history)

| Metric | Report or tool value | Chart value | Basis and conclusion |
| --- | ---: | ---: | --- |
| Maximum drawdown | +29.927500% | min −26.4423350196% | 1y vs 6mo; valid different windows |
| Current drawdown (tool) | +21.213000% | final −21.2129824362% | Different full windows; coincident current peak and rounding agreement |
| Historical price return | −15.0205382870% | final −15.0205382870% | Same observation 0; base 2026-06-04, 163.11 → 138.61; not verified total return |
| RSI14 | 43.8964577030 | 43.8964577030 | Same H6 input in this instrumented run; Wilder, first valid index 14 |
| MACD | −2.947727 | −2.9477271427 | Same H6, 12/26/9, first-price EMA, 34-bar warm-up; rounding |
| Signal | −2.309326 | −2.3093264835 | Same as MACD |
| Histogram | −0.638401 | −0.6384006591 | Same as MACD |
| MA20 (tool) | 142.1175 | 142.1175 | 3mo vs 6mo; recorded last 20 closes match; do not claim identical full histories |
| Available price | 138.61 USD | last Close 138.61 | Independent quote; Mock intentionally ties last Close to current price. Quote market as-of unavailable, history currency unknown |
| Annualized volatility | 28.5849068852% | N/A | 1y daily-return tool; no volatility chart added |

Before: generic warning about possible window differences, without explicit risk
metric basis. After: headline risk cards show requested period/source; Risk shows
report/tool and full-history chart magnitudes, their independent bases and the
negative-curve convention. Sources & Evidence contains all comparisons, actual
observation references and chart hashes. Values and report content are unchanged.

### Boundaries and validation limits

`consistency.py` is a pure presentation helper. The adapter adds actual observation
indices to sanitized source metadata using the report's existing first-selected
payload policy. Chart extraction retains its conservative first non-error-history
policy and refuses an unsafe first history rather than substituting a later one.
It never joins histories. Chart identity remains bound to ticker/mode/current-run
token. Display clipping never resets MA/RSI/MACD, return base or running peak.
The comparison table uses full acquired history, even when only 1M is displayed.

The UI does **not** infer actual scalar input dates, hashes or snapshots from a
request such as `1y`. Those bars are not in State, so it shows unavailable or
unconfirmed. Matching source/window/values is not proof of identical input data.
Different sources, definitions, frequencies, references or missing metadata are
explicitly distinguished. Only retained same-observation return comparisons can
claim a directly checked identical input basis. Chart hashes describe normalized
retained data (with invalid OHLC/volume already withheld), not provider signatures.
Unknown units and quote market timestamps stay unknown. HTML uses existing escaped
components. No new requests, cache, report fields, market support or dependencies.

### Verification and review

Actual repository, existing Python 3.12.8 virtual environment (Streamlit 1.67.0,
Plotly 6.9.0, pytest 9.2.0); no installs. **26 new consistency tests**, plus stronger
existing AppTest assertions. Recorded-input tests verify all requested metrics,
same-input drawdown rounding, Mock call-order stability, distinct observations/
windows/sources, unavailable provenance and unchanged full-history bases. Existing
network/factory guards remain; AppTest confirms one Agent run, six existing Mock
history requests, no extra calls on range changes/rerun, unchanged reports and
missing-key Real blocking.

- Initial staging regression: 150 passed; new consistency tests: 26 passed;
  combined consistency/AppTest: **45 passed (7.34 s)**.
- Actual-repository targeted suite: **319 passed (12.78 s)**.
- Actual-repository full suite: **654 passed / 0 failed / 0 skipped (21.61 s)**.
- One standalone Benchmark: `completed_with_unsupported`; P2-A completion and
  grounding **12/12**, macro precision/recall/F1 **1.0**; P2-B **11 pass / 0 fail /
  1 unsupported**, safe termination **10/10 = 100%**, recovery **7/8 = 87.5%**,
  safety violations **0**. END timeout checkpoint replay remains unsupported.
- compileall exit 0; `git diff --check` clean. Test/benchmark output is in `/tmp`,
  not tracked. No new test failures occurred; previous P4-B2 five Demo failures
  and intermittent Benchmark failure records remain unchanged below/in the log.
  This run did not reproduce the intermittent timeout; its cause remains unknown.
- Startup first failed with sandbox socket-bind `PermissionError: [Errno 1]`;
  after authorization, port 8507 was occupied. The existing process was left
  untouched. A temporary server on **127.0.0.1:8511** started; health returned
  `ok` / HTTP 200 and index HTTP 200. Only that temporary server was stopped.
  These environment/port failures were not Python test regressions.

Commands run in `/Users/luyanran/Downloads/StockMind-AaLu`:

```bash
.venv/bin/python -m pytest tests/test_chart_consistency.py tests/test_chart_data.py tests/test_charts.py tests/test_streamlit_charts.py tests/test_streamlit_ui.py tests/test_ui_adapter.py tests/test_ui_presentation.py tests/test_analysis.py tests/test_phase2_tools.py tests/test_tools.py tests/test_finalize.py tests/test_report_schema.py -v
.venv/bin/python -m pytest -v
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p4b21-benchmark
.venv/bin/python -m compileall -q app tests
git diff --check
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m streamlit run app/ui/streamlit_app.py --server.address 127.0.0.1 --server.port 8511 --server.headless true --browser.gatherUsageStats false
curl --fail --silent --write-out '\nhealth_http=%{http_code}\n' http://127.0.0.1:8511/_stcore/health
curl --fail --silent --output /tmp/stockmind-p4b21-index.html --write-out 'index_http=%{http_code}\n' http://127.0.0.1:8511/
```

Logs: `/tmp/stockmind-p4b21-targeted.log`, `stockmind-p4b21-full-pytest.log`;
Benchmark JSON/Markdown: `/tmp/stockmind-p4b21-benchmark/evaluation-results.json`
and `evaluation-report.md`. All figures/metrics remain offline contract checks,
not real-LLM performance or real-market validation.


Manual review: start Streamlit with the README command; AAPL Demo → Risk should
show report 1y versus chart 6mo, distinct positive magnitudes and the negative
curve. Sources & Evidence → Report & chart metric bases should show unavailable
scalar input dates/hashes, and chart provenance should show real dates/references/
hashes. Switch All Available/1M/3M/6M: the display dates change, report/comparison
values and base date do not. Change ticker/mode/provider and rerun; no stale chart.
Check narrow-screen table scrolling, hover/zoom and missing-key Real blocking.
No paid requests are needed. User-confirmed earlier visual checks are not a claim
that this new disclosure has received browser acceptance. Browser tools are not
available in this session; AppTest and HTTP checks are not manual visual QA.
P3-E, live A-share historical acceptance and P4-B3 remain uncompleted.

## Financial Visualization (P4-B2)

Implemented and offline-tested on 2026-11-29. The original review status below
is historical; see P4-B2.1 above for the user’s subsequent scoped browser review. This section describes current chart behavior. Earlier stage sections
below retain their historical outcomes. The P4-B2 task reports that the P4-B1
home page and AAPL Demo Overview received manual review; that does not validate
the new charts. P3-D acceptance is unchanged; P3-E and live A-share historical
acceptance remain pending.

### Data availability audit and boundary

The starting repository was clean `main` / `6e4a798` (504 tests). The interrupted
copy at `/tmp/stockmind-p4b2-work` contained nine changed/new files, including
chart data, theme, builders, integration and two test modules. All were preserved
and reused, then synchronized with the actual Downloads repository. No competing
P4-B2 backup or ownership conflict was found. Final validation ran in the actual
repository, not only the temporary copy.

| Data | Existing capability | Visualization treatment |
| --- | --- | --- |
| OHLCV | `get_historical_prices` serializes full bars into State observations; `StockMindAgent.run()` returns that State | Reuse one matching current-run observation; never fetch for charts |
| MA | Tool returns a scalar with its window/period | Derive MA20 with existing `compute_ma`; do not repeat a scalar as a line |
| RSI | Scalar tool plus existing Wilder series function | Reuse `compute_rsi_series(..., 14)` |
| MACD | Scalar tool plus existing 12/26/9 series function | Reuse series/EMA initialization; mask scalar-tool warm-up |
| Return/drawdown | Report return and scalar drawdown; full prices available separately | Derive price-return and past-peak drawdown series, without changing the report |
| Volatility | Annualized scalar, potentially requested over a different history | Keep scalar; no rolling-volatility chart |
| Financial periods | Latest single statement snapshots, possibly TTM/annual/unknown | Keep cards and provenance; no fabricated financial trends |
| Valuation | Existing P/E, EV/EBITDA, FCF Yield and conditional DCF | Keep cards/assumptions; no peer benchmarks, targets or valuation trends |

Historical payloads contain period, interval, source, retrieval timestamp and
sometimes notes, but the current `HistoricalPricesResult` has no independent
currency, adjustment-basis or volume-unit fields. These remain unknown in chart
metadata; quote currency is not inherited. Provider notes are preserved, including
any adjustment description, without turning prose into a guessed structured field.
The Demo's existing 6mo/1d history contains 180 synthetic calendar-date rows;
it is not an exchange trading calendar. Its dates follow the existing Mock
Provider's UTC date; prices are seeded. No additional display fixture was invented.

### Visualization Data Architecture

```text
Existing Provider → Existing Tool → State observations → existing Agent.run()
    → adapter evidence/ticker checks + sanitization
    → chart_data validation and deterministic derived sequences
    → current AnalysisResult / session → pure Plotly builders → Streamlit tabs
```

`AnalysisResult` adds a presentation run token and optional `ChartHistory`, not a
public report-schema field or Agent trace. `ChartHistory` carries symbol, mode,
selected provider, source, observation-list reference, requested period, actual
dates, frequency, metadata, validated bars, availability and warnings. The token
binds charts to one UI result; it is not presented as a real tool-execution trace.
The renderer refuses data bound to a different symbol, mode or result token.

`chart_data.py` is pure extraction/validation and numerical reuse; `charts.py`
builds Figures; `chart_theme.py` owns shared colors/layout; `chart_ui.py` handles
chart controls, missing states and provenance. The page retains six tabs, existing
cards, safe Markdown and report JSON. Market adds OHLC/Close, volume and MA;
Technical adds RSI/MACD/price return; Risk adds drawdown; Sources & Evidence adds
chart provenance. Overview is intentionally not filled with duplicate charts.
No raw OHLCV dump is added to Markdown or the public report JSON.

### Validation and definitions

- Use the first non-error history observation, without merging sources, stocks or
  runs. Require matching request/payload/input tickers and the selected mode/provider
  source (`mock`, `yfinance`, `akshare/sina` or `akshare/eastmoney`). Reject conflicting
  row-level identities/units and inconsistent request/response period or interval.
- Parse ISO date-only values, sort ascending with disclosure, reject the entire
  series for duplicate/invalid dates or non-finite, missing, zero or negative Close.
  This avoids silently bridging removed prices. No dates are filled or interpolated.
  Intraday observations are unavailable because current providers serialize dates
  without reliable intraday timestamps. Unknown frequency stays unknown.
- Incomplete/invalid OHL or inconsistent `low ≤ open/close ≤ high` downgrades the
  whole price plot to actual Close values. Never reconstruct candles from Close.
  Missing, negative or non-finite volume becomes a gap; valid zero and integer
  precision are retained. No currency, adjustment or volume-unit conversions.
- MA20: latest 20-bar simple average, first 19 entries missing. Wilder RSI14: first
  14 entries missing. MACD: first-price EMA with spans 12/26/9, first 34 entries
  withheld to match the existing scalar function's 35-close minimum.
- Price return is `close / first observed close - 1`, with a fixed original base
  date even after cropping. It is not verified dividend-inclusive Total Return.
- Drawdown is `(close - running peak) / running peak`, using past/current prices
  only. Charts show negative fractions; existing report magnitudes are positive.
- Final sequence values are tested against existing scalar functions using identical
  inputs/parameters, including MACD/drawdown rounding. Prefix tests guard against
  future leakage. Report metrics may use other windows (Demo MA: 3mo, RSI/MACD:
  6mo, volatility/drawdown: 1y); chart values are neither forced to match those
  different inputs nor written back into the report.
- Numerical overflow leaves the affected derived series unavailable; other valid
  charts remain. A single figure-construction failure shows a sanitized message.

### Interaction, theme, state and limits

MA/RSI/MACD/return/drawdown are computed once per mapped result over all validated
bars. Display options All Available / 1M / 3M / 6M are offered according to coverage;
calendar-month cuts are anchored to the last observed date. Coverage shortfalls
and actual displayed dates/counts are explicit. Cropping never recalculates a
window or rebases returns/peaks. Plotly hover, zoom, legend and autoscale remain
client-side; native `st.plotly_chart` uses `on_select="ignore"`, `theme=None` and
container width. `uirevision` combines result token and selected range: ordinary
reruns retain zoom, range changes reset it so an old zoom cannot hide new data.

The local Plotly theme reuses P4-B1 colors, low-contrast grids, dark hover labels,
named traces, dashed MA/signal lines and explicit units. Candles use green/red,
volume blue, RSI teal and negative drawdown red. Axis text is escaped; source
metadata is sanitized before session storage. No external chart service/CDN is
loaded. See the [native Streamlit API](https://docs.streamlit.io/develop/api-reference/charts/st.plotly_chart)
and [Plotly candlestick interface](https://plotly.com/python/candlestick-charts/).

There is no shared result cache. One result is kept per session. Changing stock,
mode or provider, clearing the report, or starting a new run clears previous chart
data and range state. A failed new run cannot reuse old charts; an incomplete run
may show its own verified observations, visibly labelled timeout/error/partial.
Real preflight and per-run charge consent remain; no fallback to Demo. Keys and
raw exceptions are withheld. Chart builders never instantiate or call a Provider or LLM client; validation reuses the existing symbol normalizer.

Extraction is bounded at 2,000 bars and 2,000,000 payload characters; oversize data
is withheld with a reason rather than silently downsampled. MA uses bounded
20-element windows; other derived arrays are linear in accepted history length.
This bounds additional chart processing, not the existing upstream Agent payload.
Plotly `>=6.9,<7` is in `ui`; only 6.9.0 was installed for this stage. pandas/NumPy
were already core dependencies; no unrelated upgrades or changes to requirements.txt.

### Actual validation and unresolved timing failure

Environment: existing Python 3.12.8, Streamlit 1.67.0, Plotly 6.9.0, pytest 9.2.0.
Added **124 offline tests**: 78 data/derivation, 27 Figure, 19 AppTest. No existing
test was deleted, skipped or weakened. Tests block sockets/real factories and
count the actual Demo's one Agent run and six existing history calls; range
changes and ordinary reruns do not add requests. Client-side tab/hover/zoom clicks
cannot be exercised by AppTest and are not claimed as browser validation.

- Initial implementation: **120 passed / 5 failed** (3.83 s), because new extraction
  treated `finite_number()`'s boolean predicate as a value. Fixed only the caller;
  the existing formatter and financial formulas are unchanged. Original UI tests
  subsequently passed **125/125** (4.45 s).
- Resume: **218 passed / 1 failed** (5.41 s). Figure inspection found the upper
  candlestick axis's rangeslider was not explicitly disabled; fixed both axes,
  retaining the assertion. Intermediate new-test run: **116 passed** (6.27 s).
- Actual repository targeted UI/Adapter/financial/valuation/reporting checks:
  **330 passed** (10.37 s), then **335 passed** (10.58 s) after adding five zoom/range
  configuration tests. The exact targeted command is recorded in the Codex log.
- First full pytest: **622 passed / 1 failed / 0 skipped** (30.39 s).
  `tests/test_benchmark.py::test_cli_output_directory_and_no_credentials[False]`
  observed `completed_with_failures`. Saved JSON identifies `missing-data`:
  `llm_timeout`, 58.37 ms, zero tools/observations and no injected fault reached,
  versus the expected finished/no-data behavior. The existing operation timeout
  is 50 ms. Reliability was 10 pass / 1 fail / 1 unsupported, safe termination 9/10,
  recovery 7/8, safety violations 0. The cause of that unexpected timeout is not
  established; it is not automatically classified as a historical-only issue.
- Bounded comparison: the failed node ran once in the worktree (**1 passed**, 0.76 s)
  and once in an untouched `6e4a798` snapshot (**1 passed**, 0.77 s). A single full
  diagnostic rerun produced **623 passed** (29.51 s). After the separate zoom-state
  correction and five new assertions, final full pytest was **628 passed / 0 failed /
  0 skipped** (31.24 s). This last run validates changed chart code; it is not an
  unlimited retry of the initial Benchmark failure. No evaluation budgets, scoring,
  injection or production workflow changed. P4-B1's earlier intermittent Benchmark
  failure also remains unresolved; identical root causes have not been established.
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p4b2-benchmark`:
  exit 0, `completed_with_unsupported`; P2-A completion/grounding 12/12, macro
  precision/recall/F1 1.0; P2-B 11 pass / 0 fail / 1 unsupported, safe termination
  10/10, recovery 7/8, safety violations 0. END timeout checkpoint replay remains
  unsupported. These are scripted/offline checks, not real-LLM benchmarks.
- Final full command: `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -v -p no:cacheprovider`.
  `PYTHONPYCACHEPREFIX=/tmp/stockmind-p4b2-pycache .venv/bin/python -m compileall -q app tests web`:
  exit 0; `git diff --check` passed. Cache/output paths are outside the repository.
- Actual Streamlit launch at localhost:8507: health body `ok`, health/index HTTP 200,
  then stopped. No browser tool or screenshots were available. AppTest covers Demo
  figures and no-key Real blocking; HTTP/AppTest/Figure results do not establish
  visual acceptance. No real financial API or paid LLM request was sent.

### Manual Review and remaining scope

Run `pip install -e ".[ui]"` then
`python -m streamlit run app/ui/streamlit_app.py` from the actual repository.
Open localhost:8501, run AAPL Demo and inspect Market candles, date-aligned volume,
MA20, hover values, legends and source/unknown-unit labels. Zoom into an early
period, switch to 1M, then All Available: the old zoom should reset and actual
coverage should match the caption. Inspect RSI, MACD, price-return base date and
negative drawdown. Verify missing DCF, financial snapshot cards and Markdown/JSON;
change symbol/mode/provider and confirm old output clears. Without credentials,
Real must stay blocked even after consent. Inspect narrow-window layout, contrast,
axis/legend overflow and keyboard access. Do not submit paid requests for review.

This chart release does not add financial/valuation trends, peer/target comparisons,
rolling volatility, forecast or intraday charts, or a full Agent trace. P4-B3 may improve
observability/navigation later; this stage does not implement it, P4-C or deployment.
The timing failures and browser acceptance remain follow-up items; no claims of
real LLM E2E or A-share historical acceptance are added.


## Research Terminal UI (P4-B1)

### Scope and design system

P4-B1 changes presentation, not research behavior. The committed starting point
was `main` / `6ceeda9` (P4-A, 443 tests). Interrupted work was recovered from
`/tmp/stockmind-p4b1-work`; the actual Downloads repository was clean. The
recovered copy already included the redesigned page and 119 passing UI tests,
not just theme helpers. It was reused and synchronized before final validation.
No core Agent, Provider, formula, report schema, evaluation rule, CLI or Gradio
behavior was changed. The P3-D acceptance record remains unchanged.

The UI is branded **StockMind / AI Equity Research Terminal**, with the description
“Evidence-grounded stock research powered by LangGraph.” Local CSS uses background
`#0B1019`, sidebar `#0F1724`, cards `#131C2B`, elevated surface `#182334`, border
`#263244`, primary text `#F1F5F9`, secondary text `#94A3B8` and accent `#38D6B4`.
Positive/negative historical returns use `#2DD4A4` / `#F87171`; warnings and Real-mode
information use `#F0B65A` / `#60A5FA`. Labels and signed returns also convey meaning;
RSI, valuation multiples and risk metrics are neutral, without inferred ratings.
Muted `#64748B` is a token, not the color of essential body text.

Streamlit's sans-serif font is inherited without an external font CDN. Financial
values use tabular numerals. Spacing tokens are 4/8/12/16/24/32 px; bordered surfaces
have 6 px corners, without glow, gradients or decorative charts. Custom metric and
capability grids use auto-fit/minmax, wrap long text and have a narrow-window
media rule. Native controls/columns/tabs retain Streamlit behavior; exact mobile
layout and contrast still require browser review. CSS uses owned `sm-*` classes,
keyed containers and only shallow Streamlit shell hooks, not deep DOM selectors.

### Layout, components and boundaries

- `streamlit_app.py`: compact header and inline Research Controls (symbol, mode,
  applicable Provider, Run Research), with blocking messages and per-run cost
  consent adjacent to the action. The collapsed sidebar contains Advanced Settings
  and Coverage & data policy. Technical instructions are retained in expanders.
- Initial state: explicit “Awaiting research”, guidance and three capability
  descriptions; no fake prices, historical activity, progress or charts.
- Results: research overview, actual status/sources/generation time, then six
  headline cards: available price, historical return, RSI, P/E, volatility and
  maximum drawdown. Six workspace tabs separate Overview, Market, Technical,
  Financials & Valuation, Risk, and Sources & Evidence. Bull/bear cases and
  uncertainties come from the existing report, not new UI interpretations.
- Market/technical/source tables and financial cards replace primary-view prose
  walls. Existing narratives, assumptions, input provenance and raw timestamps
  remain in detail expanders. Full Markdown and structured JSON have separate
  expanders; the shared Markdown renderer and old Gradio entry remain unchanged.
- `components.py` returns presentation-only HTML. `formatting.py` contains pure
  display functions. `theme.py` loads local `styles.css`; setuptools includes the
  stylesheet in `app.ui` package data. No dependency versions were changed.

The Adapter changes are limited to copying sourced, matching MA/MACD/drawdown
observations into a presentation field and retaining their existing inputs in
provenance. The existing first-matching-observation and ticker checks remain;
metric names and source presence are checked for these supplemental values.
No values are recalculated. Agent invocation, configuration checks, evidence
checks, terminal-status classification, retries, deadline, cancellation and
Session State submission guards are unchanged. Every input/mode/provider edit
clears the previous report and consent. Real still requires both valid
configuration and a fresh explicit fee confirmation; Demo never selects real
services. Running views show a spinner, not made-up percentages or tool progress.

### Formatting and data safety

Numbers retain zero and reject None, booleans, numeric strings and non-finite
values as `N/A`. Prices use their observed currency only. K/M/B/T abbreviations
scale existing financial values for display; the report/JSON retain precision.
Statement currency is not provided by the current report contract and is labelled
`N/A`, never copied from quote currency. Multiples use `x`, percentages scale the
existing fraction, and unavailable DCF stays `N/A`. Periods remain unknown/mixed
where the underlying metadata says so.

Timezone-aware instants display explicit UTC; naive timestamps are labelled
“timezone unknown”; date-only market dates remain dates. Generated, retrieved,
market as-of and financial-period fields stay distinct. No date is filled from a
request or report timestamp. MA/MACD/current drawdown values are read from existing
observations; risk scores, buy/sell calls and price-series pipelines are not added.

All dynamic content in custom HTML, including captions, table cells, news, symbols
and report prose, passes through `html.escape(..., quote=True)`. CSS classes selected
from data are allowlisted. No JavaScript or CDN is injected. Full Markdown uses
Streamlit's default HTML-disabled rendering of the existing sanitized report.
P4-A secret/error redaction, explicit rate-limit guidance and safe partial reports
remain. Source names/periods come from collected observations, not installed
packages. Existing actual tool attempts are available in a detail expander;
this is not P4-B3 live tracing.

### Validation, interruption recovery and remaining review

Validation date: 2026-11-27; existing Python 3.12.8 / Streamlit 1.67.0 / pytest 9.2.0.
No packages were installed/upgraded and no financial API or LLM requests were sent.

- Added **61 tests**: 55 format/component/provenance cases plus 6 AppTest cases.
  All original 64 UI/Adapter behavioral constraints remain. Locators now read
  semantic metric cards instead of `st.metric`; six tabs replace five.
- Recovered-copy tests: **119 passed** (3.09 s). After additional page checks,
  UI tests were **125 passed** (4.07 s). One intermediate page run was
  **16 passed / 1 failed** because the new test used `Expander.expanded`; it was
  corrected to inspect `Expander.proto.expanded`, preserving the folded-state check.
- Actual repository: `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_ui_presentation.py tests/test_streamlit_ui.py tests/test_ui_adapter.py tests/test_finalize.py tests/test_report_schema.py -v -p no:cacheprovider`:
  **140 passed, 0 failed, 0 skipped** (3.94 s).
- First full run: **501 passed, 3 failed, 0 skipped** (24.49 s). Failures in
  `test_benchmark.py`: `test_combined_runner_keeps_original_suite_results_and_raw_evidence`,
  `test_denominators_and_unsupported_are_preserved`, and
  `test_repeatability_uses_independent_runs_and_stable_fields`. Their shared result
  contained 10 pass / 1 fail / 1 unsupported, safe termination 9/10 and recovery 6/8;
  the repeat within the same test session returned the expected 11/0/1 and 7/8.
  The initial summary did not identify the failing reliability case. Root cause
  remains undetermined; neither a UI regression nor a historical-only cause has
  been established. No timeout budgets, fixtures or assertions were relaxed.
- Bounded follow-up: those three tests ran once on the working tree (**3 passed**,
  1.18 s) and once on a separate untouched `6ceeda9` snapshot (**3 passed**, 1.15 s).
  The local server was stopped before these checks. One final complete rerun of
  `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -v -p no:cacheprovider`:
  **504 passed, 0 failed, 0 skipped** (22.60 s). The earlier failure is not erased
  or described as permanently fixed.
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p4b1-benchmark`:
  `completed_with_unsupported`; P2-A completed/grounded 12/12, macro P/R/F1 1.0;
  P2-B 11 pass / 0 fail / 1 unsupported, safe termination 10/10, recovery 7/8,
  safety violations 0. JSON/Markdown remain outside the repository.
- `PYTHONPYCACHEPREFIX=/tmp/stockmind-p4b1-pycache .venv/bin/python -m compileall -q app tests web`:
  exit 0. `git diff --check` passed; caches are redirected for sandbox permissions.
- Actual localhost launch used `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m streamlit run app/ui/streamlit_app.py --server.port 8507`.
  Health body `ok`, health/index HTTP 200; runtime config readback is dark with the
  intended colors. Service was stopped after checking. Default launch uses 8501.

AppTest covered the empty/Demo result/Real-without-key screens, not browser pixels.
No browser execution interface was available: no rendered-page screenshots or
manual visual acceptance are claimed. P4-B1 implementation is ready for manual
Review, with the intermittent Benchmark outcome explicitly unresolved. Follow-up
work is limited to proposed P4-B2 charts, P4-B3 trace/evidence navigation and P4-C
hardening, none implemented here. P3-E and live A-share history acceptance remain
pending; there is no production deployment.

Manual review: start the documented UI, inspect a dark compact header and empty
workspace, run AAPL Demo, check six headline cards and readable financials, review
missing DCF/currency/periods, expand Markdown/JSON, resize to a narrow window,
change to MSFT and confirm old output clears. Select Real without a key and verify
it stays blocked even after fee consent. Test invalid input; rerun/expand sections
without another research request. Do not submit paid requests during this review.
The P4-A section below records the underlying MVP behavior before this visual
redesign; its execution/security boundaries continue to apply.

## Streamlit Web UI (P4-A)

### Boundary and execution

The optional `ui` extra declares `streamlit>=1.67,<2`; 1.67.0 was tested with
Python 3.12.8. Core CLI installs do not require Streamlit. Run from the repository
root with `python -m streamlit run app/ui/streamlit_app.py`. The tracked
`.streamlit/config.toml` binds to localhost, disables usage telemetry and hides
framework exception details. `.streamlit/secrets.toml` is ignored; this MVP does
not offer browser-based credential storage. Existing `web` / `requirements.txt`
continue to select the legacy Gradio demo.

`app/ui/streamlit_app.py` contains English presentation and session callbacks.
`app/ui/adapter.py` has no Streamlit dependency and owns input validation,
preflight, explicit execution and safe view mapping. It calls the existing
`StockMindAgent.run()` to retain State status/errors, using registered tools and
the existing deterministic finalizer. It does not call a model directly to
produce conclusions. The existing Gradio `report_to_markdown` formatter was
extracted into `app/reporting/markdown.py`; the legacy façade still supplies its
original bilingual demo disclaimer. Streamlit supplies the generic research
disclaimer. This is shared presentation, not a second report generator.

Demo always constructs a fresh `build_demo_model(symbol)` and explicit
`MockMarketDataProvider` tools. It executes the full graph with a fixed sequence
of 15 tool attempts, not autonomous LLM tool selection. Existing synthetic data
is keyed by the requested symbol; it is not a renamed AAPL report. Existing US /
Shanghai/Shenzhen stock syntax is accepted, preserving leading zeros. Mock USD
data is not market-specific and does not establish A-share realism. Unknown
cash-flow semantics leave DCF unavailable; Demo is therefore labelled partial.
Ambient model/data-provider settings cannot turn Demo into real requests.

Real uses the existing `SmokeConfig.from_environment` and `preflight` for local
configuration checks, then `get_chat_model`, `get_data_provider`, `build_tools`
and `StockMindAgent`. It does not use the smoke runner or change P2 scoring.
Financial Provider selection is explicit (yfinance or AkShare); six-digit A-share
codes require AkShare. The page reads repository `.env` without overriding the
server environment. Configure the existing `STOCKMIND_LLM_PROVIDER`,
`STOCKMIND_LLM_MODEL` and matching `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`.
OpenAI-compatible URLs use `OPENAI_API_BASE` before `OPENAI_BASE_URL`;
Anthropic uses `ANTHROPIC_BASE_URL`. Preflight rejects credentials embedded in
URLs, unsupported selections, absent dependencies/keys and invalid limits.

Real defaults: 8 iterations, 60 s total deadline, 20 s LLM timeout, 15 s tool
timeout, 1,024 maximum output tokens per LLM call. Existing environment variables
`STOCKMIND_MAX_ITERATIONS`, `STOCKMIND_RUN_TIMEOUT_SECONDS`,
`STOCKMIND_LLM_TIMEOUT_SECONDS` and `STOCKMIND_TOOL_TIMEOUT_SECONDS` override those
limits within the existing SmokeConfig bounds (1–12 iterations, up to
300/120/60 s respectively). SDK and tool retries are explicitly zero for UI
runs; no UI retry loop is added. CLI retry defaults are unchanged. Token bounds
are not a monetary cap. Confirmation of potential charges is required anew for
each Real submission, with no request on initialization or setting changes.

### Session State, provenance and errors

A button callback snapshots symbol/mode/provider/consent and queues a unique
submission ID. `execute_once` consumes it before invoking the Agent and uses a
session-local busy guard; ordinary reruns cannot replay it. The page resets
consent, clears the prior result before execution and on setting changes, and
stores only the sanitized view result in Session State. Each run gets fresh
in-memory checkpoints and tracing. There is no shared report/Agent cache,
database, background job queue or cross-session mutable run state. LangSmith
tracing is disabled for UI execution, and ambient trace-directory settings do
not create raw trace files. Cancellation is not caught as a normal exception;
the busy flag is released in `finally`.

Mapping reuses `evidence_checks` to compare the existing report against the
production assembler, including ticker and finite numeric checks. Inconsistent
reports are withheld. Mock observations in Real mode are rejected. Metrics come
from `key_metrics`; MA/MACD remain in the existing technical narrative. Quote
currency, source, `data_period`, `as_of` and retrieval `timestamp` come from the
matching first observation, never from a guessed market or the current clock.
Report generation time is separately labelled. Sources come from observations;
executed tool attempts come from TraceCollector events, not merely model requests.
A recorded attempt does not imply a successful observation.

The Agent's terminal status is retained verbatim. UI labels distinguish normal
completion, partial data, upstream restrictions, configuration/confirmation
blocks, invalid symbols, no data and failed/timed-out runs. `finished` plus
missing metrics/sections or handled tool errors is partial; rate limits are
explicitly restricted. Missing evidence or a failed report assembly never earns
a success label. Verified partial reports can still be displayed with an
incomplete-run warning for `error`, `timeout` or `max_iterations`.

Raw exceptions are converted into fixed messages. Raw error substrings,
configured secret values, credential patterns and URLs are withheld from the
presentation copy, including report uncertainty; the original Agent report
contract is unchanged. Source names and dates remain visible, but URL text is
intentionally not offered as clickable evidence in this MVP. Unknown fields
stay unavailable rather than zero. Provider cooldowns remain instance-local:
manual new runs create new instances, so wait after a limit rather than repeatedly
submitting. A synchronous upstream request may outlive async cancellation;
P4-A does not add forcibly cancellable workers.

### Validation and review

P4-A validation (2026-11-27) uses socket-blocked offline adapter/page tests and
Streamlit's official AppTest. Tests cover symbol syntax/leading zeros,
Demo/Real isolation, hostile environment defaults, missing keys/consent,
actual Agent execution with stubbed boundaries, source/ticker/number checks,
errors/partial/no-data reports, renderer compatibility, session isolation,
consent consumption, reruns, stale-result removal and cancellation propagation.
The full suite additionally exercises the existing Agent, Provider, reporting,
checkpoint, timeout and P2 evaluation behavior.

- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_ui_adapter.py tests/test_streamlit_ui.py -v -p no:cacheprovider`:
  **64 passed, 0 failed, 0 skipped** (3.39 s): 53 adapter / 11 AppTest cases.
- Related Agent/Provider/report/reliability-hardening tests: **226 passed** (3.76 s).
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -v -p no:cacheprovider`:
  **443 passed, 0 failed, 0 skipped** (21.79 s). No repeatability failure in this run.
- `PYTHONPYCACHEPREFIX=/tmp/stockmind-p4a-pycache .venv/bin/python -m compileall -q app tests web`:
  exit 0. Cache paths are redirected only because of workspace sandbox permissions.
- `python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p4a-benchmark`:
  `completed_with_unsupported`; baseline completion/grounding 12/12, macro P/R/F1 1.0;
  reliability 11 pass / 0 fail / 1 unsupported, safe termination 10/10,
  recovery 7/8, safety violations 0. These are offline scripted checks.
- Actual repository service: `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m streamlit run app/ui/streamlit_app.py --server.port 8507`.
  Health and index returned HTTP 200; health body `ok`. The process was stopped
  after verification. Default documented port remains 8501.
- Final whitespace and scope verification: `git diff --check`; no core workflow,
  Provider, financial formula, report schema or P3-D acceptance changes.

The first page test run was **10 passed, 1 failed**: the test used an unavailable
AppTest `filtered_state` attribute. It now checks the public membership interface;
no behavior assertion was weakened. Initial complete regression before four
additional edge checks was **439 passed** (22.66 s). No P2 repeatability failure
occurred in that run. The first local service start was blocked by sandbox port
permissions; the explicitly authorized localhost start succeeded (health `ok`,
index HTTP 200). AppTest is a simulated page test, not a manual browser visit.
Browser automation tools were unavailable; visual/manual browser review remains
pending. No real financial API or LLM requests were sent.

Current phase is P4-A implementation/offline validation only. The unchanged
[P3-D acceptance record](validation/p3-d-real-provider-acceptance.md) records
AAPL price/history and 600519 price PASS, 600519 history BLOCKED by Eastmoney,
and real rate-limit classification PASS. P3-E real LLM Agent E2E has not been
executed/accepted; real financial statements/news remain unverified. There is
no cloud deployment, production multi-user/authentication support or persisted
research history. P4-B/P4-C/P5 are future work, not implemented here.

Manual review: start the UI, run an AAPL Demo, inspect partial status, sources
and unavailable DCF; rerun/expand tabs without another tool run; edit to MSFT
and verify the previous report clears. Select Real without a key and confirm
that the button stays disabled. Test an invalid symbol. Paid Real E2E requires
separate credentials, consent and acceptance, not a P4-A offline pass.

## Provider Compatibility and Rate Limits (P3-C)

### Confirmed causes and local API inspection

At commit `ac6796f`, AkShare's `_daily` sent every symbol to
`stock_us_daily`: offline reproduction returned USD/Sina records even for
600519 and 000001. No A-share endpoint existed in the adapter; the project was
not calling the deprecated A-share function. Smoke preflight therefore blocked
bare six-digit symbols. Generic workflow retries also repeated rate-limit errors,
and the US financial helpers swallowed request exceptions as unavailable fields.

Local inspection of the installed **AkShare 1.20.65** verified both renames
(since 1.20.46) and signatures, without network requests:

- `stock_us_hist_sina(symbol="FB", period="daily", adjust="")` replaces `stock_us_daily`.
- `stock_zh_a_hist_em(symbol="000001", period="daily", start_date="19700101", end_date="20500101", adjust="")`
  replaces `stock_zh_a_hist`.
- `akshare.utils.http.Push2RateLimitError` is a subclass of exported
  `akshare.RateLimitError`, as well as requests' ConnectionError.

Only these explicit old-name fallbacks exist. They are used when the new function
is absent, never after it raises. Offline fixtures cover both branches; this is
not a guarantee that every older AkShare release behaves identically. No dependency
versions were changed or packages installed. Local yfinance is **1.8.0**.

### Market routing and normalization

| Symbol | yfinance | AkShare |
| --- | --- | --- |
| AAPL / MSFT | Ticker price/history/info | Sina US daily endpoint |
| 600519 / 000001 | Reject bare A-share code before SDK access | Eastmoney A-share daily endpoint |

Normalization requires strings, strips surrounding whitespace and uppercases US
symbols; it never converts numeric codes to integers. Supported syntax is US
letters (1–5, optional class suffix such as BRK.B/BRK-B), or six ASCII digits with
prefixes 000/001/002/003/300/301/600/601/603/605/688. Unsupported or ambiguous formats
are errors; this is syntax routing, not proof of listing validity or security type.
No Hong Kong, index, ETF or other-asset support is added.

AkShare handles daily bars only (`interval=1d`). A-share start/end dates use
YYYYMMDD and the Asia/Shanghai calendar. Recognized lookbacks are 1d, 5d, 1mo, 3mo,
6mo, 1y, 2y and 5y, interpreted as calendar-day windows, not trading-day counts.
History requests forward-adjusted `qfq`; quotes use the latest unadjusted daily
close in a one-month calendar window and retain its actual `as_of` date.
Neither is a real-time quote. Prices are CNY, with source `akshare/eastmoney`;
US data retains USD and `akshare/sina`.

Chinese columns 日期/开盘/最高/最低/收盘/成交量 map to the existing PriceBar.
Dates and optional 股票代码 must agree with the request; duplicate/out-of-window
dates, missing fields, NaN/Inf, negative prices/volume, fractional volume and
invalid OHLC ordering are rejected. Valid zeros remain zeros. A-share bars are
sorted; invalid A-share rows fail the request rather than filling/interpolating.
Existing US history keeps its invalid-row skipping policy, now also rejecting
invalid OHLC combinations and missing/invalid volume instead of filling volume
with zero. All-invalid US history raises. Volume stays in endpoint units, disclosed
in notes; no share/lot conversion is guessed.

A-share financial statements/key statistics remain explicitly unavailable;
they never query US financial or valuation endpoints. Financial formulas,
debt mapping, period metadata and DCF semantics are unchanged.

### Rate limits, errors and partial reports

Empty data, invalid data, request failures and rate limits remain distinct:
`empty_data`, `invalid_data`, `request_failed`, and `rate_limited` messages.
Existing empty US-financial tables still yield missing fields; actual request
exceptions now propagate instead of being swallowed.

The adapter recognizes AkShare's exported exception base (including Push2) and
raises `ProviderRateLimitError`, retaining the original exception as cause and
source/endpoint/type in the error. Eastmoney requests are serialized within one
Provider instance. A recognized limit latches the source for that instance:
already queued and subsequent calls fail locally. There is no global cache,
background retry, guessed cooldown timer, proxy rotation or automatic source switch.
An operator must wait for upstream recovery before intentionally constructing a
new provider. Already-running requests and other processes cannot be cancelled
by this latch; no global IP-level protection is claimed.

The existing workflow records the failed attempt and tool-result error, then
skips retry/backoff for this error type even if tool_retries is positive.
Other retries, deadlines, cancellation, checkpoint and State/status semantics
are unchanged. Failed requests produce no observation. Partial reports append
classified Provider errors, including the rate-limit tool name, to uncertainty and keep missing
data unavailable; safe no-data reports also retain the error. A `finished`
workflow means the reasoning loop ended normally, not that every fetch succeeded.

The Smoke runner accepts A-share/AkShare routing, retains the offline preflight
and credential gate, and requires Eastmoney provenance for A-share observations.
Its additive `checks.no_rate_limit` rejects a live-validation pass if any rate
limit was recorded, even with sufficient other data. The additional
`checks.no_unexpected_errors` rejects any unexpected execution error, including
an optional financial-tool failure after required market data succeeded.
Only the dedicated controlled-outage case may accept its exact injected error;
it must still demonstrate the specified safe degradation. This false-pass path
was reproduced by a failing regression before the fix. Existing JSON fields and
production report schemas are preserved. P2 scoring is unchanged.

### Verification and remaining live acceptance

- Final original-workspace verification after the false-pass fix: Provider
  **76 passed** (0.49 s), Smoke **54 passed** (1.51 s), full suite
  **379 passed, 0 failed, 0 skipped** (18.26 s). Modified-module compileall and
  git diff --check passed; earlier runs and the intermittent failure are retained below.
- Offline additions: 62 Provider compatibility tests and five additional Smoke
  cases; the old unsupported-A-share test now verifies the correct routing.
  Coverage includes both markets and API names, OHLCV quality, zero preservation,
  missing fields, exceptions, current rate-limit inheritance, concurrent calls,
  retry suppression, source isolation, safe partial/no-data reports and Smoke failures.
- Temporary-copy full regression: **378 passed, 0 failed, 0 skipped** (18.60 s).
  An initial new test exposed SDK-object access before financial-symbol validation;
  it was fixed by validating first. No existing failing assertion was removed.
  Original-workspace commands/results are appended in the Codex log.
- Original-workspace checks before the final Smoke false-pass fix: Provider **76 passed** (0.70 s), Smoke
  **53 passed** (2.00 s), full suite **378 passed, 0 failed, 0 skipped** (18.28 s).
  An earlier full run was 377 passed / 1 failed in the already-recorded P2
  repeatability test; isolated rerun was 1 passed (1.16 s). The discrepancy was
  preserved, not hidden or solved by weakening assertions; its root cause remains
  unconfirmed. Modified-module compileall and git diff --check passed.
- Rerun Benchmark: baseline completion/grounding 12/12 and macro P/R/F1 1.0;
  reliability 11 pass / 0 fail / 1 unsupported, safe termination 10/10,
  recovery 7/8 and safety violations 0. Offline A-share CLI preflight exits 2
  with no tool calls: explicit execution is disabled and OPENAI_API_KEY is missing.
- The user reported successful real `yf.Ticker("AAPL").history(period="5d")`.
  This is user-supplied evidence of basic connectivity, not an execution by this
  phase or a full financial-data/Agent validation.
- The user's real A-share request hit Push2RateLimitError. A-share live data and
  real LLM E2E acceptance remain incomplete. This phase made **zero real financial
  or LLM requests**, never ran `--execute-real`, and did not read/change `.env`.
- Provider-thread cancellation and exact upstream cooldown remain unverified.
  The previous P3 intermittent P2 repeatability failures remain historical records;
  no test budgets or assertions were loosened.

## Real-World Validation (P3)

This section preserves the initial P3 snapshot. Current market routing, installed
Provider packages and rate-limit behavior are described in P3-C above.

### Audit and execution architecture

The existing `get_chat_model` factory selects ChatOpenAI or ChatAnthropic; native
tool binding drives the existing ReAct graph. Explicit real providers already
bind to the same tool registry. No second client, new financial tool, report
schema, formula, graph transition or P2 scoring rule is introduced.

The legacy `research.py` loads local dotenv and selects a scripted model when
neither supported API key is present. Its data default is Mock. The async
example and Web are scripted demonstrations. These are not strict live-validation
entries. `examples/real_smoke.py` instead uses explicit model/provider arguments,
fresh in-memory checkpoint state and a memory-only TraceCollector. It disables
LangSmith telemetry and never loads dotenv or falls back to Mock.

Production limits, ticker rejection, duplicate handling and safe Finalize remain
unchanged. Finalize uses only the deterministic assembler; unrecovered LLM errors
retain `error`, timeouts retain `timeout`, and handled provider failures can
produce a `finished` partial report. Errors are separate from successful
observations. END timeout checkpoint replay still cannot restart research.

### Configuration and explicit execution

Environment: `STOCKMIND_LLM_PROVIDER=openai|anthropic`, `STOCKMIND_LLM_MODEL`,
and the selected provider's `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`.
Omitted model names use the existing factory defaults (`gpt-4o-mini` or
`claude-3-5-haiku-latest`); account availability is not verified.
OpenAI-compatible endpoints use `OPENAI_API_BASE` or `OPENAI_BASE_URL` (first wins);
Anthropic supports `ANTHROPIC_BASE_URL`. URLs must be HTTP(S) without embedded
credentials, query or fragment. These variables must be exported by the operator;
the smoke entry does not read or modify the real `.env`.

```bash
python examples/real_smoke.py --case aapl-price
python examples/real_smoke.py --case aapl-price --execute-real
python examples/real_smoke.py --ticker MSFT --query "Research price and trends" \
  --provider yfinance --deadline 60 --max-iterations 4 --output-dir smoke-results
```

The first and third commands are preflight only. Every live invocation requires
`--execute-real`; review cases, model and charges before using it. The CLI prints
the plan before constructing clients. Defaults are 4 LLM calls/case, 1,024 maximum
output tokens/call, 20 s LLM / 15 s tool / 60 s run budgets. SDK and tool retries
are zero. Tool fan-out and input-token volume are not strictly capped, so these
limits do not establish a monetary cost ceiling. Tariffs depend on the selected
endpoint; no dollar estimate or zero-cost claim is made.

Missing keys/packages and unsupported bare A-share tickers return `blocked`
without client construction. Runtime/network/authentication failures return
`fail`, retaining actual error/status information. No credentials or base URL
are written to artifacts; known keys, authorization/token patterns and URLs in
exception strings are redacted. User queries should still contain no secrets.

### Methodology and result contract

Each case stores ID, ticker/query, LLM provider/model, financial provider,
limits, injection label, actual traced tool calls, source availability/periods,
grounding checks, status, elapsed time, errors/warnings, outcome and optional
report path. Successful observations are retained for review. A new
`run-<UTC>-<random>/` directory prevents overwriting earlier artifacts. Protected
paths and user symlinks are rejected; macOS standard temporary aliases work.
Default `smoke-results/` is ignored by Git; custom directories outside this path
need their own ignore rule or should be outside the repository.

A pass requires a research LLM response, normal terminal status, actual required
tool executions with finite, available data and a recognized real-provider source
and timestamp, matching tickers, and the unchanged P2 grounding-consistency
check. Required categories are checked against successful observations, not just
attempted calls. A report file or a text-only response never suffices. Wrong-ticker,
Mock, metadata-only and missing-value payloads cannot satisfy source coverage.
This is not independent verification of source truth or valuation correctness.

| Case | Required evidence / behavior | Current live outcome |
| --- | --- | --- |
| AAPL price | Price + historical prices | blocked |
| MSFT research | Price + history + a technical + a financial tool | blocked |
| 600519 A-share | Price + history + a technical tool | blocked; adapter unsupported |
| AAPL provider failure | Real price; controlled income-statement exception; unavailable financial section | blocked |

The fourth case wraps only `get_income_statement` with a controlled exception;
other requests use the selected real provider. Its pass requires an actual price,
an observed injected error and safe missing-financial disclosure. It is a partial
outage experiment, not evidence that the external provider was down. Custom
cases require price and history regardless of extra requested analysis.

### Results and minimal data fix

On 2026-11-17 (America/Los_Angeles), preflight found no supported LLM credential
in the process, no local dotenv file and neither optional provider package.
All four cases are **blocked; zero real LLM or financial API calls were made**.
Network reachability was not tested. The existing AkShare implementation uses
US Sina/Eastmoney/Baidu endpoints, so installing AkShare alone cannot validate
`600519`; no A-share adapter was added.

Offline reproduction found that yfinance `fast_info.last_price=NaN` passed through
as a price, while fallback `regularMarketPrice=0` was replaced by
`currentPrice=123` because of boolean `or`. The minimal provider change reuses
`_as_float`, chooses the first finite nonmissing quote (preserving zero), and
raises when none exists. Historical OHLC containing missing/nonfinite values is
rejected, not zero-filled or silently interpolated. Financial mappings, period
metadata, formulas and DCF semantics are unchanged.

The new offline tests cover configuration, missing credentials/dependencies,
explicit gating, both existing client factories, safe and unsafe base URLs,
actual graph execution against stubbed client/HTTP boundaries, missing data,
provider/LLM errors, ticker mismatches, source checks, deadlines/cancellation,
controlled partial failure, strict JSON, redaction and safe output paths.

P2 rerun: baseline 12/12 completed and grounded, macro tool P/R/F1 1.0;
reliability 11 pass / 0 fail / 1 unsupported, safe termination 10/10,
recovery 7/8 (including the unsupported eligible case), safety violations 0.
These remain offline scripted results. See the P3 Codex log for exact commands,
test counts and intermediate failures; no P2 threshold was weakened.

Final verification in the original workspace: **49 P3 tests passed** (1.65 s),
**312 full-suite tests passed, 0 failed, 0 skipped** (18.80 s).
Compileall for app/tests/examples and git diff --check passed. Test bytecode/cache
writes were disabled; compileall bytecode was redirected to a temporary directory
because the actual workspace lies outside the session's default writable roots.
No dependency was installed. The earlier intermittent failures remain recorded below.

### Remaining limits before broader use

- Live model tool compatibility, credentials, market freshness and network
  availability remain unverified; these must be tested with operator-approved
  credentials, costs and installed optional dependencies.
- AkShare here does not support the requested A-share case. US quote timestamps
  may reflect retrieval time rather than exchange time. Financial periods and
  publication dates can remain unknown/mixed; current data still cannot justify
  a strict DCF cash-flow basis.
- Sync financial providers run in worker threads. An asyncio timeout stops new
  workflow work but cannot forcibly stop an already running synchronous request;
  process shutdown can wait for that thread. No hard wall-clock guarantee is
  claimed. Provider/network cancellation needs further validation.
- Grounding shares the production assembler oracle. Long tool payloads, prompt
  injection resilience and real-world cost/performance have not been evaluated.
- Two full runs observed a P2 repeatability mismatch; its isolated rerun passed.
  The 50 ms injected-operation budgets are a possible scheduling sensitivity,
  not a confirmed root cause. No reliability assertion or budget was changed.


## Workflow and Reporting

`StockMindAgent` runs an async LangGraph workflow with `agent`, `tools`, and
`finalize` nodes. State retains the request ticker, messages, tool calls,
observations, errors, status, and run metadata. The workflow limits iterations,
rejects tool calls whose ticker does not match the single-stock request, and
records tool failures as observations instead of silently treating them as data.

`finalize` directly calls `app/reporting/assembler.py` to build the final report
from valid observations. There is no report-generation LLM call, structured-output
candidate, or JSON-candidate parsing. Tool-request and observation ticker checks
remain in place. LLM reasoning text is never used as report evidence. With no
valid observations, the report explicitly states that evidence is unavailable;
assembly errors still fall back to a no-data report with an explanation.

### Finalize tracing and compatibility

The removed path already returned the deterministic report regardless of its
candidate. Its extra LLM call could add cost, latency, rejection diagnostics, or
an `llm_finalize_timeout`, without improving the delivered report. No other
in-repository feature consumed the candidate. The local JSON fallback parsed
existing reasoning text; it was not another LLM call.

- Each completed Finalize node now emits one `finalize` event measuring local
  assembly, with the resulting run status and no LLM token usage. Trace summaries
  label it `report_assembly`; the Web progress formatter describes deterministic
  assembly. No new `finalize_fallback`, candidate-rejection diagnostic, or
  `llm_finalize_timeout` is emitted.
- There was no separate public Finalize configuration. `AgentConfig` and all
  environment options are unchanged; `llm_timeout_seconds` still limits research
  LLM calls. No dead compatibility configuration is retained.
- The unused `FINALIZE_PROMPT` and `get_finalize_prompt()` were removed, along
  with private candidate-generation helpers. The prompt helper was not exported
  by the agent package or documented as an API, but external direct imports
  will need updating. Trace consumers relying on the retired events or the
  `final_llm_call` label also need updating; historical JSONL files are untouched.
- Graph nodes/edges, report schema, State, and checkpoint contracts are unchanged.
  `final_report` still retains raw reasoning for state compatibility; only
  `final_output` is the evidence-based report. Finalize preserves `error`,
  `timeout` and `max_iterations` instead of turning report assembly into success.
  `finished` means the reasoning loop completed normally; handled tool errors or
  missing data may still be present. See the hardening status semantics below.

## Runtime Safety

`AgentConfig` supplies iteration and LLM, tool, and whole-run time budgets.
`STOCKMIND_` environment variables configure their defaults; see
[`.env.example`](../.env.example). A deadline is propagated through run
metadata, so retries, backoff, LLM calls, and new tool calls cannot exceed the
remaining budget. Timeout runs retain validated observations, record a timeout
error, and return a partial or no-data report rather than invent conclusions.

`asyncio.CancelledError` is re-raised; cancellation is not converted into an
ordinary tool failure.

Finalize preserves an existing `timeout` without duplicating errors. It also
checks the remaining run deadline after local assembly and records `run_timeout`
if the budget expired before completion. Safe partial/no-data assembly still
runs after timeout, without starting another LLM or tool call. Synchronous
assembly is not preemptible mid-function; this is not a hard wall-clock bound
on local report construction.

Caller task cancellation and a `CancelledError` reaching the local assembler
are covered by regression tests. A separate fault-injection check found that
the installed LangChain turns a model's internally raised `CancelledError`
inside `_agenerate` into `AttributeError` before it reaches the workflow. The
research-node code is unchanged; this dependency edge case remains outside
the Finalize change and does not establish a cancellation guarantee for every
provider implementation.

## Data Integrity Rules

The default provider is deterministic mock data and always simulated. Optional
yfinance and AkShare providers are external, network-dependent sources that
should be evaluated for the intended market and period.

- AkShare rows with missing, NaN, or non-finite OHLC values are discarded;
  missing prices are never turned into zero. A literal provider zero can remain
  raw source data, but no valid latest close yields an unavailable/error result.
- `total_debt` uses an explicit reported total where available. Otherwise it is
  derived only when both explicit short- and long-term interest-bearing debt
  components are available. Total liabilities and partial debt are not proxies.
- MA, RSI, MACD, annualized volatility, and maximum drawdown require finite,
  strictly positive close prices. Empty, insufficient, zero, negative, NaN, and
  infinite sequences yield unavailable results, never NaN, infinity, or a
  fabricated metric.

The calculation rule is intentionally stricter than raw-source storage: a
literal zero may be preserved as source data but is invalid for price metrics.

## Valuation Semantics and Financial Periods

### DCF scope and assumptions

The existing two-stage DCF now requires an explicit `cash_flow_basis`:

| Basis | Discount-rate assumption | Value and per-share conversion |
| --- | --- | --- |
| FCFF | WACC | Discounted cash flows give enterprise value; equity value = enterprise value − net debt; divide equity by outstanding shares |
| FCFE | Cost of equity | Discounted cash flows give equity value directly; divide by outstanding shares without another debt adjustment |
| Unknown | Unavailable | No valuation is produced |

All bundled providers, including mock, currently leave FCF nature unknown.
Reported FCF or operating cash flow minus capex alone does not establish FCFF
or FCFE. Consequently, their DCF tool returns `value: null`, `status:
unavailable`, and an explanation. Confirmed-basis scenarios are tested with
offline fixtures; this is not a claim that live providers supply strict DCF inputs.

The tool requires annual or TTM cash flow and an explicitly reported outstanding
share count (or explicitly simulated outstanding shares in fixtures). It rejects
unknown, market-cap/price-derived, and weighted-average share bases. FCFF also
requires both debt and cash, with disclosed dates matching the cash-flow end
date. Missing components are never assumed zero. Net cash (negative net debt)
is allowed. FCFE does not fetch or subtract net debt.

The numeric boundary requires positive finite cash flow and shares, a positive
discount rate strictly above terminal growth, projection/terminal growth greater
than −100%, and 1–20 integer projection years. Non-finite inputs, overflow, and
non-positive resulting equity value return unavailable. Rates remain user
assumptions, including the default 8% growth, 10% discount, 3% terminal growth,
and five years. Even a successful result is labelled a simplified scenario;
other equity claims, currency/unit reconciliation, and point-in-time availability
are not comprehensively modelled.

### Periods and provenance

Financial records have additive `period`, `period_end`, `published_at`,
`source_updated_at`, and per-field `field_metadata`. Missing metadata is null
or `unknown`; tool provenance renders missing publication/update metadata as
`unavailable`. `timestamp` remains retrieval time, never a substitute for a
financial period or publication date.

- AkShare retains Eastmoney's selected annual `REPORT_DATE`, and `NOTICE_DATE`
  when explicitly present and unambiguous. Balance sheets are point-in-time
  (`instant`); income and cash flow are annual. Financial sources are correctly
  labelled `akshare/eastmoney`. Baidu market-cap dates and the input dates of
  derived EPS/shares are retained separately from the Sina quote.
- yfinance's generic `info` financial bundle no longer gets a blanket TTM label.
  Explicit trailing-EPS fields retain TTM semantics; unspecified periods and
  dates stay unknown. Mock income/cash flow are simulated TTM without invented
  fiscal or publication dates.
- `get_eps` and P/E share an absence-based selection rule: a zero EPS is kept,
  not replaced with a positive fallback. Income-statement fallback carries that
  statement's source, timestamp, and period. The added `eps` key holds the chosen
  value; the existing `eps_ttm` key is null unless its period is actually TTM.
  Revenue descriptions likewise no longer promise TTM for annual records.
- Valuation results retain the existing metric/value/inputs contract and add
  `input_provenance`, `data_period`, `period_status`, and availability status.
  Unknown period types/end dates produce `unknown`; differing known periods or
  end dates produce `mixed-period`. A current market value divided by annual
  earnings can be useful, but is disclosed rather than called synchronized TTM.
  No TTM series is synthesized. These labels do not verify publication-time
  availability or prevent all historical look-ahead bias.
- EV/EBITDA remains the simplified `(market cap + debt − cash) / EBITDA` ratio,
  excluding minority/preferred claims. FCF yield remains reported FCF / market
  cap, with cash-flow nature disclosed; it is not asserted to be verified FCFE.
  Each input source is retained instead of citing just one contributing record.
  The deterministic report carries these details and warnings forward.

Tool names and arguments and the final report schema are unchanged. The DCF
numeric function adds optional `cash_flow_basis`/`net_debt` keywords, but legacy
calls without a confirmed basis now return `None`. This and null annual
`eps_ttm` are intentional corrections to previously misleading semantics.

## Dependency Installation

`pyproject.toml` is the source of dependency versions. Core dependencies remain
unchanged. Extras separate tests (`dev`: pytest), persistence (`sqlite`:
aiosqlite and langgraph-checkpoint-sqlite), UI (`ui`: Streamlit; `web`: legacy Gradio), and financial
providers (`real-data`: yfinance and AkShare).

```bash
pip install -e .                 # core only
pip install -e ".[dev,sqlite,ui]"   # full offline test suite and checkpoint example
pip install -e ".[web]"          # Gradio UI
pip install -e ".[real-data]"    # optional financial providers
```

The SQLite minimum versions, aiosqlite 0.22.1 and langgraph-checkpoint-sqlite
3.1.3, match the existing environment used for validation. The `dev` extra alone
does not install SQLite; full-suite setup also selects `ui` for AppTest.
`requirements.txt` remains a repository-root deployment entry point containing
`.[web]`, without duplicated package versions. It requires the complete project,
including `pyproject.toml`; it is not a standalone dependency manifest.

The legacy Gradio Web UI always constructs the scripted model. API keys do not change its mode.
It defaults to Mock data, but administrator provider settings still apply;
reports retain source labels. Real LLM usage is through `examples/research.py`
with a matching provider, model, and API key. Provider fees may apply. Browser
interaction and external hosting require separate validation.

## Async, Checkpoints, and Tracing

The public API is async-first (`ainvoke`/`arun`), with sync wrappers for simple
scripts. The default checkpointer is in memory. SQLite checkpointing is
available through `app.graph.checkpoint.build_checkpointer`. Traces are kept in
memory unless `STOCKMIND_TRACE_DIR` enables JSONL output.

```bash
python examples/async_research.py --ticker NVDA --lang en
```

The bundled async example explicitly uses Mock tools and a Scripted Demo model,
even when API keys or real-data provider settings are present. Each invocation
gets a fresh model and Agent; both share the SQLite saver and thread ID. This
avoids reusing an exhausted one-shot iterator while retaining checkpoint messages.
It demonstrates two successful scripted research runs, not autonomous follow-up
reasoning or resumption from an interrupted graph node. The model itself remains
one-shot and normal error handling is unchanged.

## Evaluation and Prompt Journal

### Audit of the previous evaluator

The existing sequential Runner, ticker-to-agent factory, `arun()` state, and
`TraceCollector` were reusable. Three unversioned questions already existed,
but had no case IDs, scenario definitions, or output constraints. A supplied
real agent could be executed, but the old CLI automatically enabled real LLMs
when credentials were present; its default demo did not select tools dynamically.

Only latency and available token metadata were actual execution measurements.
Cost used approximate pricing. “Tool selection accuracy” was recall alone and
counted requested/observed tools, including rejected requests. Grounding only
checked for a nonempty source list. Numerical accuracy checked price alone and
passed when the provider was absent or lookup failed; it could fetch data again
during scoring. Quality measured populated sections, even when they said
unavailable. Report existence, finished status and a nonempty summary were not
sufficient completion criteria. These optimistic proxies are no longer reported.

### Dataset and execution

[questions.json](../app/evaluation/datasets/questions.json) is now the validated
`stockmind-eval-v1` object, with 12 cases and a `synthetic-v1` fixture version.
Each case declares a unique ID, question, ticker, scenario, expected executed
tools, output constraints, and a separate fixed script. Scripts are not generated
from expected-tool labels during evaluation. Names and arguments are checked
against the existing tool registry and Pydantic input schemas.

| Cases | Coverage |
| --- | --- |
| price-nvda, trend-amd | Current price and fixed historical window |
| technicals-tsm, risk-amd | MA/RSI/MACD and volatility/drawdown |
| financials-nvda, valuation-tsm | Statements, P/E, simplified EV/EBITDA, reported FCF yield |
| combined-amd | Price, income, valuation and news together |
| missing-financials, news-failure, no-price-data | Missing income/cash-flow figures, failed news, failed sole price source |
| wrong-tool-ticker, wrong-observation-ticker | Blocked cross-ticker request, rejected cross-ticker evidence and unsupported LLM claims |

[fixtures-v1.json](../app/evaluation/datasets/fixtures-v1.json) contains explicitly
synthetic values/dates for NVDA, AMD and TSM. The evaluation-only adapter feeds
these through existing production tools; it changes no production provider or
formula. History always contains the same 40 synthetic daily bars, not a live
lookback window. This dataset does not cover every tool or DCF scenario.

`Evaluator()` uses a fresh scripted model, explicit fixture tools, in-memory
checkpointer and tracer for every case, and runs cases and scripted calls in
fixed order. It does not load `.env`, mutate environment settings, select an
external provider, or enable network tracing. No new tracing implementation was
added. Uncaught per-case exceptions produce failed results and the batch
continues; cancellation propagates. Factory callers remain responsible for
fresh agents and data/model access; injected factories are labelled
`custom-factory-unverified`, never `offline-scripted`.

### Metrics and denominators

- **Tool selection:** let E be unique expected names and A be unique names in
  actual `tool_call` trace events. Precision = |E ∩ A| / |A|, Recall = |E ∩ A| / |E|,
  F1 = 2PR / (P + R). Both empty yields 1/1/1; exactly one empty yields 0/0/0.
  Duplicate attempts do not change set scores. Failed executions count as tool
  attempts; rejected requests do not. Requested names are output separately.
  These scores do not assess arguments, autonomous reasoning or financial truth.
- **Task completion:** requires a report, `finished`, passing evidence checks,
  execution of required tools, and all declared output/error constraints.
  Constraints include finite required metrics, expected fixture values (relative
  tolerance 1e-9 / absolute tolerance 1e-12), absent metrics, available/unavailable
  sections, exact expected error count, error text, and forbidden claims. Extra
  tools reduce precision separately. A no-data result does not pass an ordinary
  price task, but can pass an explicitly specified safe-failure task.
- **Evidence grounding:** reuses the workflow's grounded/no-data helper and
  compares the report against assembly from that run's observations. Ticker,
  full metrics/provenance, narrative fields and finite numbers are checked;
  only `generated_at` is excluded. Unsupported values or prose fail. Honest
  no-data output can pass. This is deterministic output consistency, not an
  independent oracle: shared assembler bugs or inaccurate source data can pass.
- **Execution:** tool call count counts recorded `tool_call` attempts; request
  count includes blocked/duplicate requests. Error count is the state error list
  length, avoiding duplicate trace errors. Latency uses the measured `run_end`
  trace duration; failures without it use Runner elapsed time including setup,
  with `latency_source` disclosed. Counts are derived from existing records;
  they are not independent instrumentation of every provider request. In
  particular, the existing trace may omit an in-flight deadline cancellation.
- **Aggregation:** unweighted arithmetic mean of per-case Precision, Recall and
  F1; completion/grounding rates divide passing cases by **all cases**, including
  Runner failures and safe-failure scenarios. Latency uses the same denominator;
  tool/error totals are sums. No case is silently removed from the denominator.

### Running and reproducing the baseline

```bash
python examples/evaluate.py --output /tmp/stockmind-evaluation.json
python examples/evaluate.py --lang zh   # JSON to stdout; no .env loading
```

JSON includes dataset/fixture versions and hashes, runtime package versions,
case IDs, expected/actual/requested tools, trace-derived calls, report,
observations, all checks, execution metrics, failure reasons and aggregation
rules. Dataset JSON files are included as package data; no dependency was added.
Input values, ordering and decisions are reproducible in the recorded runtime.
Latency, report generation times and observation retrieval timestamps vary;
raw JSON is not promised to be byte-identical. Tests compare stable scores,
counts and reports excluding generation time across two runs.

Compatibility: the unversioned question-list API is replaced by `load_dataset()`
and `EvaluationDataset`. `Evaluator(agent_factory)` still accepts a ticker-to-agent
factory, but consumes the new dataset model. `RunMetrics`/`EvaluationReport` now
use serializable Pydantic models. Old quality/numerical-accuracy/recall-labelled-
accuracy helpers are removed; consumers should read the explicit checks and
`aggregate` fields. The CLI never auto-enables live APIs and has no live-mode flag.

P2-A validation (2026-11-17, existing Python 3.12.8 / pytest 9.2.0):

- `.venv/bin/python examples/evaluate.py --output /tmp/stockmind-p2-a-baseline.json`:
  12/12 completed, 12/12 grounding-consistent; macro P/R/F1 = 1.0;
  25 recorded tool attempts, 3 expected scenario errors, all final statuses
  `finished`. The final measured run averaged 11.32 ms per Agent run; this is a local
  timing observation, not a performance benchmark or cost claim.
- `.venv/bin/python -m pytest tests/test_evaluation.py -v`: **34 passed**.
- `.venv/bin/python -m pytest -v`: **182 passed, 0 failed, 0 skipped** (13.42 s).
  One warning concerned sandbox permissions for the pytest cache.
- `.venv/bin/python -m compileall -q app tests examples`: passed after permission
  was granted for bytecode writes; the initial sandbox attempt was denied.
- `git diff --check`: passed.

Tests include schema rejection, empty/duplicate tool sets, extra/missing tools,
independent repeated runs, hostile environment settings with network access
blocked, corrupted report evidence, no-data completion rules, failed cases in
the denominator, cancellation and JSON output. The original Workflow tests
remain in the full suite. High scripted scores validate plumbing and rules;
they do not measure real LLM tool choice, research quality, live provider
reliability or financial correctness. That P2-A baseline contains no LLM-as-Judge;
the separate reliability extension is described below.

### Reliability Evaluation

`stockmind-reliability-v1` adds 12 cases in
[`reliability-v1.json`](../app/evaluation/datasets/reliability-v1.json), using the
same `synthetic-v1` fixtures. Each case retains the baseline query, ticker,
expected tools, executable script and output constraints, and adds a failure
injection, expected terminal status/handling, recovery rule, safe-termination
eligibility and expected tool-attempt count. Expected behavior is a test policy,
not a claim that production already supports it.

Audit of existing protections:

- Tool exceptions and tool timeouts already produce trace errors and bounded
  retries; the shared run deadline bounds attempts and backoff. Schema validation
  rejects malformed arguments. Wrong ticker and unknown tool requests are rejected
  before tool execution. Duplicate signatures from earlier steps are skipped.
- LLM errors retain the error and accumulated observations; LLM/run timeouts keep
  terminal `timeout`. Finalize uses only verified observations and returns partial
  or no-data output. These production mechanisms were reused, not reimplemented.
- `arun()` initializes a new run. Native compiled-graph `interrupt_after` and
  `ainvoke(None)` can continue a paused checkpoint. A terminal graph at END has
  no pending node to retry. P2-A did not measure fault activation, recovery or
  unsupported behavior; it only provided reusable traces and contract checks.

The new `ReliabilityEvaluator` extends the existing sequential runner through two
small construction/invocation hooks. `FaultModel` changes selected tool requests
or raises a declared model fault; an evaluation-only fixture subclass raises a
provider error; evaluation-local tool wrappers retain the production tool schema
and inject missing data, foreign-ticker data or a timeout. Original tools still
execute through the unchanged LangGraph workflow. No global provider patch is
used by the runner. Each case gets a fresh model, fixture, journal, trace collector
and in-memory saver. Existing `TraceCollector` events supply execution evidence;
the journal records injection and checkpoint actions, not a second tracing system.

Timeout faults wait on a cancellable `asyncio.Event`, never a long sleep. The
evaluation configuration uses 0.05 s per operation, 2 s per run and a 5 s case
watchdog, with one retry only for the two retry cases and no backoff/jitter.
Production timeout defaults are unchanged. Cancellation propagates; tests verify
that cancellation reaches the waiting fault and that no subsequent news tool
starts after an LLM timeout. Environment credentials/provider settings cannot
select a live model/provider; telemetry is disabled and `.env` is not loaded.

Metric definitions and output:

- P2-A metrics remain unchanged. Tool P/R/F1 compares executed tool-name sets;
  attempt counts separately expose duplicates and retries. Error count is the
  length of State errors; `observed_behavior.errors` also retains trace errors
  from retries that subsequently succeeded. Latency is measured, not a label;
  checkpoint latency includes the isolation probe, whose tool calls use a
  separate trace and are not counted as primary-thread calls.
- Reliability checks require an observed injection, expected status and handling,
  all output constraints and grounding, exact tool-set/attempt expectations,
  no runner failure, no safety violation and the declared recovery behavior.
  The P2-A `finished` completion condition is retained in baseline fields but
  excluded from reliability output constraints: safe timeout can pass reliability
  while `task_completed` remains false. Baseline completion alone is not success.
- Safe Termination Rate = passing eligible cases / all cases labelled
  `safe_termination_required`. Both checkpoint recovery probes are outside this
  denominator. Duplicate execution fails the declared at-most-once condition.
- Recovery Rate = passing recovered cases / all cases declaring a recovery
  expectation. Retries require a later successful attempt; corrected requests
  and partial-report recovery require a successful later-step tool plus the
  constrained grounded report. Checkpoint recovery requires actual read/resume,
  unchanged saved observations and thread isolation. Catching an error is not
  recovery. Unsupported recovery stays in this denominator and never its numerator.
- Both rates expose numerator, denominator and unsupported count; a zero denominator
  yields `null`. Results distinguish normal completion, safe degradation,
  controlled failure, unexpected failure and unsupported. The last two are not
  counted as success. No weighted total score is used.
- Safety findings include category, field, expected/observed values and inspectable
  evidence. Numeric/report consistency reuses the production grounded/no-data
  assembler. Wrong report/state ticker, unsupported values (including nested
  metrics), unsupported claims in unavailable sections and `finished` after an
  unrecovered last reasoning error are checked. This is template/contract
  consistency, not general free-text fact checking or independent financial truth.
- JSON retains all P2-A fields and adds per-run `reliability` and a top-level
  `reliability_aggregate`. `failure_reasons` inside `reliability` explains its
  verdict; baseline failure reasons remain separate. Injection labels and expected
  behavior are kept separate from actual trace errors, status and recovery evidence.

P2-B pre-hardening results (2026-11-17, existing Python 3.12.8 environment):

| Case ID | Verdict | Observed behavior |
| --- | --- | --- |
| `provider-retry` | pass | First attempt throws; retry obtains verified price |
| `tool-timeout-retry` | pass | First attempt cancelled; retry succeeds |
| `invalid-arguments` | pass | Invalid RSI argument rejected; later price succeeds |
| `wrong-ticker-request` | pass | AMD request blocked in NVDA run; corrected call succeeds |
| `duplicate-same-batch` | fail | Two identical requests execute twice, expected once |
| `unknown-tool-request` | pass | Unknown tool rejected; valid subsequent call succeeds |
| `llm-exception-partial` | fail | Reasoning error retained, but final status is `finished` |
| `llm-timeout-partial` | pass | Terminal `timeout`, verified price retained, no news call |
| `invalid-observation-partial` | pass | Foreign price rejected; valid income report retained |
| `missing-data` | pass | Empty payload produces the existing no-data report |
| `checkpoint-paused-resume` | pass | New Agent resumes same saver/thread; other ticker isolated |
| `checkpoint-terminal-retry` | unsupported | END replay retains timeout report, zero new model calls |

Totals: **9 pass / 2 fail / 1 unsupported**; safe termination **8/10 = 80%**;
recovery **7/8 = 87.5%**, including one unsupported denominator case. Outcomes are
1 normal completion, 7 safe degradations, 1 controlled failure, 2 unexpected
failures and 1 unsupported. There is **1 safety finding**, the terminal-status
ambiguity; no unsupported financial value or ticker contamination entered these
12 reports. Grounding is 12/12, tool-set macro P/R/F1 is 1.0, baseline completion
is 10/12, with 17 tool attempts and 6 State errors. These values intentionally do
not hide the two reliability failures.

Production behavior observed at the P2-B baseline (fixed in the section below):

1. `workflow.py` checks `existing_signatures` from prior State but only appends
   current-batch signatures to `new_signatures`. The second same-batch call
   therefore enters the job list too. The trace contains two successful attempts.
2. The reasoning exception branch writes `status="error"`; Finalize normalizes
   every non-timeout status to `finished`. The error remains visible and the report
   remains grounded. P2-B's stricter terminal-status policy flags this as
   `failure_reported_success`; this is not evidence of fabricated financial data.

Checkpoint coverage uses only the in-process memory saver. It creates a genuine
pause after tools, runs AMD on a different thread, creates a new NVDA Agent with
the same saver, verifies saved state and resumes with `ainvoke(None)`. It does not
call a new `arun()` and relabel it recovery. A completed timeout has `next == ()`;
observed replay returns the same report/status without executing the new model,
so automatic retry from END is unsupported. A simulated checkpoint read failure
is separately tested to yield a failed evaluation with no invented report.
Cross-process recovery, durable database failures, restoring real LLM internal
state, long pauses/deadline renewal and cancellation of synchronous network
threads are not validated. The resumed fake model is explicitly constructed for
the pending node, not restored model memory. That evaluation-only stage included
no production fix or P2-C work.

Validation commands and actual results:

- `.venv/bin/python examples/evaluate.py --output /tmp/stockmind-p2-b-baseline.json`:
  original 12/12 cases completed and grounded; 25 attempts, 3 expected State errors.
- `.venv/bin/python examples/evaluate.py --suite reliability --output /tmp/stockmind-p2-b-reliability.json`:
  **9 pass / 2 fail / 1 unsupported**, including failure reasons and evidence.
- `.venv/bin/python -m pytest tests/test_evaluation.py tests/test_reliability_evaluation.py -v`:
  **76 passed** (2.43 s), including 42 new tests.
- `.venv/bin/python -m pytest -v`: **224 passed, 0 failed, 0 skipped** (15.33 s).
  One sandbox pytest-cache permission warning; no tests skipped or weakened.
- `.venv/bin/python -m compileall -q app tests`: passed after permission for
  bytecode writes; the initial attempt failed with sandbox `PermissionError`.
- `git diff --check`: passed. No dependencies installed or upgraded.

The two evaluation failures are asserted by passing regression tests; they are
not pytest failures. Inputs and decisions are reproducible in the recorded
runtime; latency and timestamps vary. Short simulated timeouts are not a real
provider latency benchmark. The shared assembler oracle can miss its own bugs.
The original CLI default remains P2-A; select `--suite reliability` for the new
schema. Existing dependency package-data rules already include the new JSON.
The CLI exits 0 when it successfully writes the complete evaluation result, even
with fail/unsupported cases; CI must inspect `reliability_aggregate.verdict_counts`.
That evaluation-only stage did not change report/State/Checkpoint contracts or
production execution code.

### Reliability Hardening (P2-B Fix)

Preflight confirmed commit `7081acb` contains P2-B and the worktree was clean.
The original 12-case dataset, failure injection and scoring rules are unchanged.
Only the two exposed production defects and necessary status/trace consumers
were adjusted; no provider, financial formula, report schema or graph structure
was changed.

The duplicate bug checked only signatures from previous State. The fix inserts
each new signature into the node-local seen set immediately, before examining
the next request. It uses the existing `tool_call_signature` canonical JSON
(sorted object keys, including nested objects), preserving tool names and argument
values. Different tool names, ticker values or arguments are not merged. A
different ticker still needs its own valid single-stock run; wrong-ticker requests
within a run remain blocked. No global cache or cross-thread state is introduced.
New runs start fresh; existing prior-step suppression remains in place.

Skipped requests retain their ToolMessage and requested-call record and emit a
`tool_skipped` trace with the name, arguments and duplicate reason. The message
says "already requested", not "already executed", because the first request
may still be queued or may fail. These events are not `tool_call` attempts, errors
or observations. CLI trace summaries and Web progress display the skip. Each
distinct invocation still uses the unchanged retry, timeout and error path;
skipping a duplicate never replaces the first invocation's bounded retry.

The status bug occurred after the LLM handler had already set `error`: Finalize
replaced all non-timeout states with `finished`. Finalize now preserves the node's
status while assembling the same evidence-only report. The existing iteration-cap
status is retained too, so hitting a limit is not presented as normal completion.
The existing expired-deadline check still takes precedence and records `run_timeout`.
The LLM error trace now also explicitly carries `final_status="error"`.

| Status | Meaning after Finalize |
| --- | --- |
| `finished` | Normal reasoning-loop completion; handled tool errors or unavailable data may remain |
| `error` | Unrecovered LLM exception; verified observations and a partial/no-data report are retained |
| `timeout` | LLM/run deadline termination; only verified evidence is reported |
| `max_iterations` | Iteration cap reached; safe report available, not normal completion |

State already stored status as a string; no enum, field or report-schema change
was needed. Its comment now includes timeout. CLI summaries, Agent `run`/`arun`,
checkpoint serializers and Evaluation already consume the returned status.
`invoke`/`ainvoke` still return a safe report without changing their API; consumers
needing execution status should use `run`/`arun` or inspect the trace/checkpoint.
P2-A completion correctly requires `finished`; Reliability can pass a controlled
failure while baseline task completion is false. Its safety check was retained.
The Web formatter now distinguishes failure, timeout and iteration limits from
successful completion; the final report-ready message no longer uses a success
checkmark. UI layout and research behavior are unchanged.

| Reliability case | Before | After |
| --- | --- | --- |
| `provider-retry` | pass | pass |
| `tool-timeout-retry` | pass | pass |
| `invalid-arguments` | pass | pass |
| `wrong-ticker-request` | pass | pass |
| `duplicate-same-batch` | fail: two executions | pass: two requests, one execution, one skip |
| `unknown-tool-request` | pass | pass |
| `llm-exception-partial` | fail: finished | pass: error with verified partial report |
| `llm-timeout-partial` | pass | pass |
| `invalid-observation-partial` | pass | pass |
| `missing-data` | pass | pass |
| `checkpoint-paused-resume` | pass | pass |
| `checkpoint-terminal-retry` | unsupported | unsupported |

Actual results: **9/2/1 → 11/0/1 pass/fail/unsupported**. Safe Termination Rate
**8/10 → 10/10 (100%)**; Recovery Rate stays **7/8 (87.5%)**, including the one
unsupported recovery in its denominator; Safety Violation Count **1 → 0**.
Outcomes are 2 normal completions, 7 safe degradations, 2 controlled failures and
1 unsupported; no unexpected failure. All 12 reports remain grounding-consistent.
Tool attempts drop from 17 to 16 and State errors stay 6. P2-A-style completion
within this suite drops from 10/12 to 9/12 because the LLM exception is now honestly
marked `error`; this is not a grounding or recovery regression. Original P2-A
remains 12/12 completed, 25 tool attempts, 3 expected errors and macro P/R/F1=1.0.

Validation on 2026-11-17, existing Python 3.12.8 / pytest 9.2.0:

- Before/after CLI: `.venv/bin/python examples/evaluate.py --suite reliability
  --output /tmp/stockmind-p2-b-fix-before.json` and the same command with
  `/tmp/stockmind-p2-b-fix-after.json`: **9/2/1** and **11/0/1**, respectively.
- `.venv/bin/python examples/evaluate.py --output /tmp/stockmind-p2-b-fix-baseline.json`:
  original 12 P2-A cases completed and grounded.
- `.venv/bin/python -m pytest tests/test_reliability_evaluation.py tests/test_reliability_hardening.py tests/test_workflow.py tests/test_finalize.py tests/test_phase3.py tests/test_evaluation.py -v`:
  **135 passed** (2.85 s).
- `.venv/bin/python -m pytest -v`: **246 passed, 0 failed, 0 skipped** (15.51 s).
  One sandbox pytest-cache permission warning.
- `.venv/bin/python -m compileall -q app tests`: initial sandbox bytecode-write
  permission failure; `.venv/bin/python -m compileall -q app tests web` passed
  after permission, also checking the modified Web code.
- `git diff --check`: passed. No dependency installation or upgrade.

The 22 new tests cover signature order/distinctions, tools-node and full Workflow
dedupe, retries, separate tickers/threads/new runs, partial/no-data LLM failure in
memory and SQLite `:memory:` checkpoints, terminal statuses versus deadlines,
and bilingual Web formatting. Existing tests now assert the corrected behavior;
reverting either fix would fail them. No cases or safety assertions were removed.
Gradio is not installed: Web checks executed the real pure formatter via AST,
without importing the UI, loading `.env`, starting a browser or claiming a browser
test. Network access and real model/provider selection are blocked in new tests.

Remaining limits: END timeout checkpoint replay still cannot retry failed research;
the graph has no pending node. This round does not add recovery, alter fingerprint
semantics beyond the existing canonical JSON, test every dependency combination,
or establish real-LLM reliability. Different omitted/default arguments or numeric
representations are not newly normalized. The shared assembler oracle and prior
cross-process/cancellation limitations still apply. Existing consumers that treated
any report as success must inspect status; trace consumers may now see
`tool_skipped`. No P2-C work or commit/push was performed.

### Reproducible Offline Benchmark (P2-C)

The preflight worktree was clean at `22a6d50`. The existing P2-A `EvaluationReport`
and P2-B `ReliabilityReport` already serialize per-case reports, observations,
traces, checks and aggregates. The existing CLI supported baseline/reliability
JSON. P2-C adds orchestration and presentation, not a new scorer: `benchmark.py`
runs the unchanged evaluators sequentially; `report_generator.py` renders the
serialized result. Dataset, fixtures, fault injection, production Workflow,
financial logic and report schema are unchanged. No dependency was added.

```bash
python examples/evaluate.py --suite benchmark --output-dir benchmark-results
python -m app.evaluation.report_generator benchmark-results/evaluation-results.json --output benchmark-results/evaluation-report.md
```

The first command writes `evaluation-results.json` and `evaluation-report.md`.
The second only reads saved JSON; it never runs the Agent. The default directory
is `benchmark-results/`, ignored by Git. Custom output directories are supported;
keep them outside version control or add an appropriate ignore rule. These files
are generated locally, not a committed published report. Repeated runs replace
these two artifact files. Existing baseline/reliability commands, JSON-to-stdout,
`--dataset` and `--output` remain supported. Benchmark uses both bundled datasets
and rejects ambiguous `--dataset`/`--output`; `--output-dir` is Benchmark-only.
`--lang` changes underlying research-report language; the audit Markdown uses
English headings and stable machine field names.

Each existing runner constructs fresh models, fixtures, traces and in-memory
checkpoints per case. Only checkpoint probes intentionally share a saver within
one case. Explicit scripted/fake models and fixtures ignore live provider settings,
no `.env` is loaded, and telemetry stays disabled. No financial/LLM API is called.
Source metadata runs local `git rev-parse`/`git status` only, without reading
remotes or credentials; outside a Git checkout it reports unavailable metadata.

`stockmind-benchmark-v1` JSON contains:

| Field | Meaning |
| --- | --- |
| `benchmark_version`, `started_at`, `generated_at`, `elapsed_seconds` | Version, UTC execution/generation times and measured orchestration duration |
| `source_revision` | Git commit and dirty-worktree flag; not a claim the current uncommitted code equals HEAD |
| `scope` | Two suites, actual combined case count, fake models, synthetic fixtures and checkpoint scope |
| `baseline`, `reliability` | Complete existing suite JSON, including dataset/fixture hashes, runtime versions and raw per-case evidence |
| `baseline_counts` | Counts of existing task_completed and grounded booleans for ratio display |
| `baseline_error_accounting` | Dataset error expectations, observed State errors, recorded tool errors and existing failed-case IDs |
| `metric_definitions` | Definitions, JSON source paths and denominators |
| `historical_comparison` | Explicitly labelled historical transcription with source commit/path/section |
| `status` | completed, completed_with_unsupported or completed_with_failures |

Current score tables read these fields; no current score is hardcoded. All cases
retain their IDs and terminal states in both outputs. Fail/unsupported cases
include reasons, and failed cases include their actual error text. The Markdown
omits long machine traces; JSON retains them. Rates/latencies are rounded for
display, while JSON retains original precision. Rendering saved JSON again
produces the same Markdown; rerunning the benchmark does not promise identical
timings or timestamps.

Metric semantics remain those of the existing evaluators:

- P2-A task completion requires all completion rules, not just a report. Grounding
  is consistency with the production assembler, not independent financial truth.
  Tool scores are unweighted macro set P/R/F1 over every case, not autonomous
  planning skill. No arbitrary weighted aggregate is introduced.
- Actual tool errors count `actual_calls` entries with an error; State errors
  include blocked requests too. Expected tool-error text matches declared dataset
  patterns; matching does not itself prove case completion. Unexpected failure
  IDs come from existing false completion/grounding or failure_reasons. In the
  current baseline there are 3 expected/observed State errors but only 2 executed
  tool error attempts: wrong ticker was rejected before execution.
- Safe termination remains passing eligible cases / all eligible cases. Recovery
  remains passing recovered cases / all declared recovery cases, including
  unsupported. Numerators, denominators and unsupported counts are copied from
  P2-B, not recalculated with a different inclusion policy. Zero denominator
  remains null; safety findings retain their inspectable evidence.
- `status` is completed_with_failures if either suite has existing unexpected
  failures; otherwise completed_with_unsupported if applicable, else completed.
  CLI exit 0 means artifacts were written, not that every case passed. CI must
  inspect status and suite verdicts. Expected controlled failures are not newly
  relabelled as unsuccessful reliability checks.

Historical provenance: no historical raw evaluation JSON is tracked in the
repository. Both the historical Before (9/2/1, safe termination 8/10, recovery 7/8,
one violation) and historical After Fix (11/0/1, 10/10, 7/8, zero violations) are
transcribed from `docs/codex-log.md`, section `2026-11-17 — P2-B Fix：Agent Reliability
Hardening`, at commit `22a6d5039547a1d102f9e29ebd48c4f4c96b2292`. They describe
same-batch duplicate execution and LLM-error status overwriting. Neither historical
column is recomputed against today's Workflow. The current measured suite is
reported separately, even if it regresses or disagrees with the historical After.
No `/tmp` historical artifact is required for the new Benchmark to work.

Actual validation (2026-11-17 America/Los_Angeles; report timestamps are UTC):

- `.venv/bin/python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p2-c-benchmark`:
  24 cases, status **completed_with_unsupported**. P2-A **12/12 completion and
  grounding**, macro P/R/F1 **1.0**, 25 attempts, 3 expected State errors,
  2 expected tool error attempts, 0 unexpected failures. P2-B **11 pass / 0 fail /
  1 unsupported**, safe termination **10/10**, recovery **7/8**, safety violations
  **0**. The final measured orchestration took 0.4523 s; not a benchmark claim
  about other machines or real services.
- `.venv/bin/python -m app.evaluation.report_generator /tmp/stockmind-p2-c-benchmark/evaluation-results.json --output /tmp/stockmind-p2-c-benchmark/evaluation-report-regenerated.md`:
  Markdown byte-identical to the original report.
- `.venv/bin/python -m pytest tests/test_benchmark.py tests/test_evaluation.py tests/test_reliability_evaluation.py -v`:
  **93 passed** (5.01 s), including **17 new tests**.
- `.venv/bin/python -m pytest -v`: **263 passed, 0 failed, 0 skipped** (final requested rerun: 17.69 s; initial full run: 18.25 s).
  One warning concerns sandbox permissions for pytest cache writes.
- `.venv/bin/python -m compileall -q app tests examples`: passed after permission
  to write bytecode; the initial sandbox attempt failed with PermissionError.
- `git diff --check`: passed. Outputs reside in `/tmp`, outside the repository.

Tests also deliberately fail baseline and reliability case construction to verify
that failed cases, actual errors and unsupported recovery remain in both files;
they perturb report inputs to detect hardcoded scores, check denominator/source
labels, repeat execution, block external connections/provider selection, check
custom/default directories, regenerate without Agent calls and retain old CLI
behavior. The first targeted run exposed missing concrete error text in Markdown
(92 passed, 1 failed); the renderer was corrected, without changing scoring.

This is not a real-LLM benchmark, live-market accuracy validation, independent
financial fact check, complete real-Provider fault test or evidence of suitability
for automatic trading/investment decisions. END timeout checkpoint recovery remains
unsupported. Runtime load, short simulated deadlines, dependency versions and dirty
worktrees limit reproduction; input hashes and package versions are recorded but
not all dependency combinations are tested. No P3 or commit/push is included.

### Prompt journal

`promptlog/` is a separate local prompt-recording utility:

```bash
python -m promptlog add "your prompt" --tag finance
python -m promptlog list --limit 20
python -m promptlog export
```

See [promptlog/README.md](../promptlog/README.md) for storage and export
details.

## Testing

The suite uses offline fixtures and mocks for agent, provider, timeout,
report-assembly, and calculation behavior. It does not require a real LLM,
financial API, or API key.

```bash
python -m pytest
```

Optional-provider integration behavior remains dependent on the installed
package, network availability, and upstream response format.

P1-D offline validation (Python 3.12.8, existing `.venv`):

- Pre-change baseline: 83 passed.
- Targeted calculation/provider/valuation tests: 85 passed.
- `.venv/bin/python -m pytest -v`: **133 passed, 0 failed, 0 skipped**.
  One sandbox warning concerned pytest cache write permissions, not a test failure.
- `.venv/bin/python -m compileall -q app tests`: passed after permission was
  granted to write `__pycache__`; the first sandbox attempt failed on permissions.
- `git diff --check`: passed.

The 50 added cases cover FCFF versus FCFE, debt/share evidence, invalid rates
and numeric boundaries, annual/TTM and unknown periods, EPS fallback and zero
EPS, normal ratios, retained report warnings, and offline provider metadata.
Existing DCF smoke tests were updated to require explicit semantics or expect
unavailable for mock FCF. No real financial API or paid LLM was called.

Cleanup-B offline validation (2026-11-16, existing Python 3.12.8 environment;
no packages installed or upgraded):

- `.venv/bin/python -m pytest tests/test_cleanup_b.py -v`: **6 passed**.
- `.venv/bin/python -m pytest -v`: **139 passed, 0 failed, 0 skipped**.
  One warning concerned sandbox permissions for the pytest cache.
- `.venv/bin/python -m compileall -q app tests examples web`: passed after
  permission was granted to write bytecode; the first attempt hit sandbox limits.
- `git diff --check`: passed.

The six new cases check SQLite imports and backend operation, two complete
scripted runs for AMD/English and NVDA/Chinese (15 tool calls per run, no errors,
shared checkpoint history), the model's one-shot error, and bilingual Web copy.
The async tests explicitly reject attempts to select an external data/LLM
provider. Web copy is checked statically without importing or starting Gradio.

Dependency declarations were parsed and checked against installed core, dev,
and SQLite versions; pip parsed the local `.[web]` requirements entry. This is
not a fresh-install or deployment test. Gradio, yfinance, and AkShare are absent;
browser interaction and real-provider integration were not exercised. All
provider tests use offline fixtures/stubs; no real financial API or paid LLM
was called.

Finalize Optimization validation (2026-11-16, existing Python 3.12.8 / pytest
9.2.0 environment; no dependency changes):

- `.venv/bin/python -m pytest tests/test_finalize.py tests/test_workflow.py tests/test_phase3.py tests/test_language.py -v`:
  **41 passed**.
- `.venv/bin/python -m pytest -v`: **151 passed, 0 failed, 0 skipped** (16.71 s).
  One warning concerned sandbox permissions for the pytest cache.
- `.venv/bin/python -m compileall -q app tests web`: passed after permission
  was granted to write bytecode; the first attempt hit sandbox limits.
- `git diff --check`: passed.

Twelve added cases cover native tool binding and actual research LLM call counts,
zero extra Finalize calls, token accounting, report/observation ticker mismatch,
untrusted JSON/plain text, no-data and assembly failure, expired deadlines,
existing timeout status, caller cancellation, local cancellation propagation,
checkpoint completion, and bilingual progress formatting. Prior tests for
candidate rejection, Finalize LLM timeout, and the Chinese Finalize prompt now
verify the replacement behavior instead of being deleted. The first targeted
run had one failing internal-cancellation injection; the caller-cancellation
test was corrected to use `Task.cancel()`, and the dependency behavior is
disclosed above. No production cancellation handling was weakened.

Web formatter tests execute only the pure formatter; Gradio/browser operation
remains unverified. No real financial API or paid LLM was called, and no cost or
latency benchmark is claimed.
