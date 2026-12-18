# StockMind

[简体中文](README.zh-CN.md)

StockMind is a stock-research agent built with **LangChain**, **LangGraph**, and
the **ReAct** pattern. It separates LLM reasoning from data retrieval and
deterministic financial calculations, then produces structured research reports
from provenance-aware observations.

> StockMind is an engineering project and research aid, not investment advice.

## Project Overview

StockMind uses an explicit LangGraph workflow rather than hiding the agent loop
behind a prebuilt abstraction. State, tool observations, execution limits, and
failures are therefore visible and testable.

Final report facts and metrics are assembled only from valid tool observations.
Finalize uses the deterministic assembler directly, with no additional LLM call.
Research-stage LLM reasoning and tool selection remain active; LLM prose or
schema-valid JSON is not evidence on its own.

Current stage: **P4-B2 Financial Visualization**, implemented and offline-tested;
interactive chart visual review is pending. [P3-D](docs/validation/p3-d-real-provider-acceptance.md)
is partially accepted; real LLM Agent E2E (P3-E) has not been accepted.

## Features

- Streamlit **AI Equity Research Terminal**: a dark workspace with compact research
  controls, six headline metrics, readable financial amounts and sourced report sections.
  Offline Demo / confirmed Real modes and partial/failure states remain explicit.
- Plotly charts from the current run’s validated history: candlesticks (or Close-only
  fallback), volume, MA20, RSI, MACD, price returns and drawdown; no extra data requests.
- ReAct-style workflow with bounded iterations, tool retries, and LLM, tool,
  and whole-run timeouts; duplicate requests within a run are skipped.
- Unrecovered LLM exceptions retain an `error` status while returning a safe
  partial or no-data report. Handled data gaps do not automatically fail a run.
- Market, financial-statement, news, technical-analysis, and valuation tools.
- Deterministic MA, RSI, MACD, volatility, drawdown, P/E, EV/EBITDA, and FCF-yield
  calculations; DCF scenarios require a confirmed cash-flow and share basis.
- Structured `StockResearchReport` output in English or Simplified Chinese.
- Explicit state, tracing, optional in-memory or SQLite checkpoints, and a
  repeatable offline scripted demo.
- Default deterministic **mock data**, clearly labelled as simulated; optional
  yfinance and AkShare providers for real-data experiments.

## Architecture

```text
User request
    │
    ▼
LangGraph ReAct workflow ──► LLM reasoning / tool selection
    │                                  │
    │                                  ▼
    └────────────────────────── Tools and providers
                                       │
                                       ▼
                         validated observations
                                       │
                                       ▼
                    deterministic report assembler
                                       │
                                       ▼
                        StockResearchReport
```

| Component | Responsibility |
| --- | --- |
| `app/agents` and `app/models` | Agent façade, prompts, LLM providers, scripted demo model |
| `app/graph` | LangGraph state, routing, deadlines, retries, and termination |
| `app/tools` | Provider access and deterministic calculations |
| `app/reporting` | Evidence-grounded report assembly and safe no-data output |
| `app/schemas` | Pydantic contracts for reports and observations |
| `app/observability` | Trace and cost-observation utilities |
| `app/ui` | Streamlit page, Agent adapter, validated chart data and Plotly figures |

The LLM interprets available observations and requests tools. It does not own
financial calculations, and a tool failure becomes unavailable data rather than
a fabricated value.

## Quick Start

Requires Python 3.11 or newer.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,sqlite,ui]"
cp .env.example .env
```

This installs the core package, test tools, SQLite checkpoints, Streamlit and Plotly for
the full offline test suite. For core-only use, run `pip install -e .`. Optional groups
are `dev` (tests), `sqlite` (persistent checkpoints), `ui` (Streamlit + Plotly), `web` (legacy Gradio), and
`real-data` (financial providers), all declared in `pyproject.toml`.

`mock` is the default data provider. It is deterministic and simulated, not
live market data. To enable optional real-data providers, install their
dependencies and set the provider in your local `.env`:

```bash
pip install -e ".[real-data]"
# STOCKMIND_DATA_PROVIDER=yfinance  # or akshare
```

To use a real LLM agent, set `STOCKMIND_LLM_PROVIDER` to `openai` or `anthropic`,
provide that provider's API key, and choose a matching `STOCKMIND_LLM_MODEL` in
`.env`. Provider charges may apply. Do not commit `.env`; it is ignored by Git.

Run the offline test suite with:

```bash
python -m pytest
```

## Example Usage

### Scripted Demo (default without an API key)

```bash
python examples/research.py --tickers NVDA,AMD,TSM --lang zh
python examples/nvda_research.py --lang en
```

Without an LLM API key, these commands use `ScriptedReActDemoModel`. It runs a
**fixed sequence** of tool calls for the supplied ticker so the workflow can be
demonstrated offline. It is not autonomous and does not dynamically choose
tools from the request. Its default results use simulated mock data.

### Real LLM Agent

```bash
python examples/research.py --tickers AAPL --lang en
```

When an OpenAI or Anthropic API key is available, `research.py` creates
`StockMindAgent` with a real chat model. The model can request registered tools
within the workflow's iteration and time limits. Data remains mock unless
`STOCKMIND_DATA_PROVIDER` is changed.

### Explicit Real-World Smoke Test

Install the `real-data` extra above, then securely export the selected provider's
`OPENAI_API_KEY` or `ANTHROPIC_API_KEY` in your shell. This entry **does not load
`.env`** or fall back to Mock/Scripted Demo. Select `STOCKMIND_LLM_PROVIDER`
(`openai` / `anthropic`) and `STOCKMIND_LLM_MODEL`; OpenAI-compatible services
can use `OPENAI_BASE_URL` (or `OPENAI_API_BASE`, which takes precedence).

```bash
# Offline preflight only; writes blocked records, makes no requests.
python examples/real_smoke.py --case aapl-price
# After reviewing the plan and potential charges, explicitly enable real requests:
python examples/real_smoke.py --case aapl-price --execute-real
# Custom case (requires sourced price and history):
python examples/real_smoke.py --ticker MSFT --query "Research price and trends" \
  --provider yfinance --deadline 60 --output-dir smoke-results
```

Omit `--case` for all four target cases; custom runs also require `--execute-real`
to make requests. Defaults: at most 4 LLM calls per case, 1,024 output tokens per
call, 20 s LLM / 15 s tool / 60 s run limits, no SDK or tool retries.
Token limits are not a monetary cap. Results and safe reports are saved under
`smoke-results/run-*/` (Git-ignored). Exit codes: 0 all pass, 1 any fail,
2 blocked with no failures. A report alone is insufficient to pass.

Daily stock routing is tested offline: US symbols such as AAPL/MSFT use yfinance
or AkShare/Sina; supported six-digit Shanghai/Shenzhen A-share codes such as
600519/000001 use AkShare/Eastmoney, preserving leading zeros. A-share financials
remain unavailable. AkShare 1.20.65 uses `stock_us_hist_sina` / `stock_zh_a_hist_em`;
explicit legacy-name fallback applies only when the new function is absent.
Recognized rate limits stop automatic retries and further requests to that source
on the same Provider instance; Smoke outcomes retain the failure.

**Recorded real-provider acceptance (P3-D):** AAPL price/history and 600519 price
passed; 600519 history was blocked by Eastmoney rate limiting. Real LLM Agent
E2E remains unverified. P4 UI development uses offline tests only and does not repeat or extend
those live acceptance claims. See the [unchanged acceptance record](docs/validation/p3-d-real-provider-acceptance.md).

### Async Checkpoint Demo

```bash
python examples/async_research.py --ticker AMD --lang en
```

Requires the `sqlite` extra. Runs two fresh Scripted Demo sequences with explicit
Mock tools and a shared SQLite thread. It preserves checkpoint messages; it does
not demonstrate autonomous follow-up reasoning or interrupted-run resume.

### Research Terminal (Streamlit)

From the repository root, with the virtual environment activated:

```bash
pip install -e ".[ui]"
python -m streamlit run app/ui/streamlit_app.py
```

Open `http://127.0.0.1:8501`. The initial page contains no analysis. Enter a supported
US symbol or six-digit Shanghai/Shenzhen code (leading zeros are preserved),
then click **Run Research**. Default **Demo Mode** runs the existing fixed scripted
model, Mock Provider and complete LangGraph workflow with no keys or real requests.
Synthetic data is generated for the supplied symbol, never relabelled from another
stock. Mock quotes use USD even for A-share codes; the sample is not market-specific. Missing DCF
remains unavailable, so a Demo can correctly show **Partially completed**.

**Real Mode:** install `pip install -e ".[ui,real-data]"`. Configure
`STOCKMIND_LLM_PROVIDER` (`openai` / `anthropic`), `STOCKMIND_LLM_MODEL` and the
matching `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` in the server environment or local
`.env` (read without overriding environment variables). Optional endpoints use
`OPENAI_BASE_URL` / `OPENAI_API_BASE` or `ANTHROPIC_BASE_URL`. Restart after changes.
Select yfinance or AkShare in Research Controls; A-share codes require AkShare.
Review model and limits in **Advanced Settings** in the collapsible sidebar,
then confirm potential charges **for each run** and click
the button. Missing configuration blocks execution; there is no Mock fallback.

The workspace has Overview, Market, Technical, Financials & Valuation, Risk,
Sources & Evidence and **Agent Execution** tabs. Cards show observed price, historical return, RSI, P/E,
volatility and drawdown; financial amounts use K/M/B/T, without guessing their
currency. Full Markdown and JSON are separate expanders. Retrieval time is separate
from market `as_of`; known instants display UTC and missing values stay `N/A`. Results are session-local; edits clear the previous
report, and ordinary reruns do not resubmit. Rate limits, timeouts and partial data
remain visible.

**Agent Execution:** after a run, inspect its measured duration, separate Agent/report
statuses, actual execution timeline and individual tool attempts. Sources & Evidence
links report fields to assembler-selected observations and execution IDs, and shows
historical input provenance. Tool success does not guarantee valid evidence; a
finished Agent can return a partial report. Retries, unavailable results, rejection,
rate limits and timeout categories remain distinct. Provider request counts and
unrecorded token/cost data stay N/A. Records are sanitized, bounded and session-local;
truncation is disclosed. Expanding inspectors or switching tabs/ranges sends no
requests. This is **post-run**, not streaming monitoring. See
[observability design and limits](docs/engineering-notes.md#agent-observability--evidence-chain-p4-b3).

**Financial charts:** Market shows observed OHLC candles (Close lines when OHLC is
incomplete), available volume and MA20; Technical shows Wilder RSI14, MACD 12/26/9
and price return; Risk shows historical drawdown. All Available / 1M / 3M / 6M
controls filter already-acquired observations, with actual dates and insufficient
coverage disclosed. Indicators use the full acquired history before filtering;
they can differ from report metrics requested over another window. Risk and
Sources & Evidence show each metric’s requested window and observation reference,
chart dates and data fingerprints. New scalar observations retain actual input
dates and scoped hashes, without copying bars. Matching execution-linked Close
fingerprints can confirm the calculation input; matching numbers alone cannot.
Legacy or incomplete provenance remains unconfirmed; positive drawdown magnitudes are distinct from the negative
curve. No extra Agent, LLM or Provider calls occur when changing the display range.

The `ui` extra includes `plotly>=6.9,<7` (6.9.0 tested). Demo charts use existing
Mock observations, labelled **Synthetic data / Demo research / Not live market data**.
Real charts require valid observations from that run and never substitute Demo data.
Historical currency, adjustment and volume units stay **unknown** when not supplied;
quote currency is not inherited. Financial/valuation history and rolling volatility
are unavailable; single-period cards and missing DCF remain unchanged. Date-only
history is supported, with a 2,000-bar limit and no resampling. Invalid or missing
history produces an unavailable message, not a fabricated chart.

No live LLM UI acceptance, streaming Agent trace, deployment or production multi-user
support is claimed. User review confirmed the AAPL Demo candles, volume, MA20,
drawdown, dark theme, Mock labels and missing-key Real block. The P4-B3 execution/evidence views and remaining browser interactions still need
manual review. See
[the consistency audit](docs/engineering-notes.md#chart--report-consistency-audit-p4-b21)
and [chart architecture](docs/engineering-notes.md#financial-visualization-p4-b2),
including unresolved intermittent Benchmark timeouts.

### Legacy Scripted Web Demo (Gradio)

```bash
pip install -e ".[web]"
python app.py
```

Open `http://127.0.0.1:7860`. This legacy UI uses a fixed tool sequence with Mock data
by default. It has no real LLM mode switch; adding an API key does not enable one.
Use Streamlit Real Mode or the research CLI above for a real LLM agent. Platforms requiring a
requirements file can run `pip install -r requirements.txt` from the repository
root; that file delegates to `.[web]`.

### Offline Evaluation

```bash
python examples/evaluate.py --suite benchmark --output-dir benchmark-results
```

Runs both versioned suites: 12 baseline cases and 12 reliability cases, with
scripted/fake models and fixed synthetic fixtures. It does not load `.env` or
select live services from API keys. Produces `benchmark-results/evaluation-report.md`
and `evaluation-results.json` in the same directory. These are **local generated
artifacts**, ignored by Git, not committed GitHub documents; `--output-dir` is configurable.

Recorded offline result (2026-11-17): baseline completion and grounding **12/12**,
scripted macro P/R/F1 **1.0**; reliability **11 pass / 0 fail / 1 unsupported**,
safe termination **10/10**, recovery **7/8**, safety violations **0**.
These are workflow and consistency checks, not real-LLM performance or independent
financial accuracy. Historical comparisons are explicitly sourced from development
records. Single-suite commands remain supported: omit `--suite` for baseline or
use `--suite reliability`, with optional `--output results.json`. See
[Benchmark usage, metric definitions and limits](docs/engineering-notes.md#reproducible-offline-benchmark-p2-c).

## Tech Stack

- Python 3.11+
- LangChain Core and LangGraph
- Pydantic
- pandas, NumPy, and matplotlib
- OpenAI or Anthropic integrations (optional)
- yfinance or AkShare data providers (optional)
- Streamlit + Plotly (optional UI); Gradio (legacy demo)
- pytest

## Current Limitations

- Default runs use simulated mock data; external providers are optional,
  network-dependent, and subject to their source coverage and availability.
- The Scripted Demo is intentionally fixed and is not LLM tool-selection
  capability.
- Real LLM output is bounded by timeouts and validated observations, but its
  qualitative interpretation is not investment advice.
- Missing, non-finite, or incomplete provider data can yield unavailable report
  sections. StockMind does not synthesize missing prices, debt, or indicators.
- Valuations disclose each input's source and period, including unknown or mixed
  periods. Current providers do not establish FCFF/FCFE, so their DCF is
  unavailable; annual EPS fallback is never labelled TTM.
- This project does not provide trading execution, portfolio optimisation, or
  historical backtesting.
- Checkpoint evaluation supports paused in-memory graph continuation; replaying
  a completed timeout checkpoint at END does not retry the failed research.

## Documentation

- [Engineering notes](docs/engineering-notes.md) — reliability, data integrity,
  async/checkpoint, evaluation, and prompt-journal details.
- [Configuration template](.env.example) — supported environment variables;
  keep your populated `.env` local.
- [Examples](examples/) — CLI and async/checkpoint demonstrations.
- [Prompt journal](promptlog/README.md) — standalone prompt-recording utility.
