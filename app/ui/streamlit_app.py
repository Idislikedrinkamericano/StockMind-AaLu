"""Run with: python -m streamlit run app/ui/streamlit_app.py"""
from __future__ import annotations

import sys
import uuid
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.ui import adapter, components as c, formatting as f
from app.ui import chart_ui, trace_ui
from app.ui.consistency import metric_basis
from app.ui.theme import stylesheet


def clear_result():
    st.session_state["result"] = None
    st.session_state.pop("chart_range", None)
    st.session_state["confirmation"] = False
    st.session_state.pop("pending", None)


def queue_submission():
    if st.session_state.get("busy"):
        return
    st.session_state["result"] = None
    st.session_state.pop("chart_range", None)
    st.session_state["pending"] = (
        uuid.uuid4().hex,
        adapter.ResearchRequest(st.session_state["symbol"], st.session_state["mode"],
                                st.session_state.get("provider", "yfinance")),
        st.session_state.get("confirmation", False),
    )
    # Confirmation is per submission, never a persistent authorization switch.
    st.session_state["confirmation"] = False



def html(content):
    # Components escape every dynamic field; only repository-owned CSS/markup is trusted.
    st.markdown(content, unsafe_allow_html=True)


def show_text(value):
    html(c.prose(value if value not in (None, "", "Not covered in this phase.") else "N/A"))


def render_result(result):
    labels = {"success": "Completed", "partial": "Partially completed", "restricted": "Upstream service restricted",
              "error": "Failed", "timeout": "Timed out", "no_data": "No usable data", "configuration": "Configuration required",
              "confirmation": "Confirmation required", "invalid": "Invalid stock symbol"}
    report = result.report or {}
    html(c.research_heading(result.symbol or "No valid symbol", result.mode, f.timestamp(report.get("generated_at"))))
    label = labels.get(result.status, "Incomplete")
    if result.status == "success":
        st.success(label)
    elif result.status in {"partial", "restricted", "configuration", "confirmation"}:
        st.warning(label + (" — missing fields remain N/A." if result.status == "partial" else ""))
    else:
        st.error(label)
    st.caption(f"Agent status: {result.agent_status or 'not started'}")
    for message in result.messages:
        st.warning(message)
    if not result.report:
        with st.tabs(["Agent Execution"])[0]:
            trace_ui.render(result)
        return
    if result.status not in {"success", "partial"}:
        st.caption("This safe report belongs to an incomplete run. It is not a successful analysis.")
    km, quote = report.get("key_metrics") or {}, result.quote
    sources = km.get("data_sources") or []
    show_text("Sources: " + (", ".join(str(source) for source in sources) or "N/A"))
    html(c.metric_grid([
        ("Available Price", f.money(km.get("price"), quote.get("currency")), "Currency: " + f.text(quote.get("currency"))),
        ("Historical Return", f.percentage(km.get("change"), signed=True), "Window: " + f.text(km.get("period")), f.return_tone(km.get("change"))),
        ("RSI", f.number(km.get("rsi"), 1), "Observed indicator · no trade signal"),
        ("P/E", f.multiple(km.get("pe")), "Multiple · see valuation periods"),
        ("Annualized Volatility", f.percentage(km.get("annualized_volatility")), metric_basis(result, "calculate_volatility")),
        ("Max Drawdown", f.percentage(km.get("max_drawdown")), metric_basis(result, "calculate_drawdown")),
    ]))
    history = chart_ui.current_history(result)
    chart_view = chart_ui.controls(history)
    with st.container(key="terminal_workspace"):
        overview, market, technical, financial, risks, evidence, execution = st.tabs([
            "Overview", "Market", "Technical", "Financials & Valuation", "Risk", "Sources & Evidence", "Agent Execution"])
        with overview:
            st.subheader("Research Summary")
            show_text(report.get("summary"))
            left, right = st.columns(2)
            with left:
                st.markdown("#### Bull Case")
                html(c.bullet_list(report.get("bull_case")))
            with right:
                st.markdown("#### Bear Case")
                html(c.bullet_list(report.get("bear_case")))
            st.markdown("#### Research conclusion")
            show_text(report.get("conclusion"))
            with st.expander("Uncertainties & coverage limitations"):
                html(c.bullet_list(report.get("uncertainty")))
        with market:
            chart_ui.market(chart_view)
            html(c.table(["Market field", "Observed value"], [
                ("Available price", f.money(km.get("price"), quote.get("currency"))),
                ("Currency", f.text(quote.get("currency"))),
                ("Price source", f.text(quote.get("source"))),
                ("Price type / period", f.text(quote.get("data_period"))),
                ("Market as-of date", f.timestamp(quote.get("as_of"))),
                ("Data retrieved at", f.timestamp(quote.get("timestamp"))),
                ("Historical window", f.text(km.get("period"))),
                ("Historical return", f.percentage(km.get("change"), signed=True)),
            ], caption="Retrieval time is not the market quote time. A daily close is not a live quote."))
            if quote.get("note"):
                show_text(quote["note"])
            with st.expander("Market narrative & observed range"):
                show_text(report.get("market_analysis"))
            st.markdown("#### Company news")
            show_text(report.get("news_analysis"))
        with technical:
            chart_ui.technical(chart_view)
            ma = result.technical.get("calculate_ma") or {}
            macd = result.technical.get("calculate_macd") or {}
            macd_values = macd.get("value") if isinstance(macd.get("value"), dict) else {}
            ma_inputs = ma.get("inputs") or {}
            html(c.table(["Indicator", "Observed value", "Basis"], [
                ("RSI", f.number(km.get("rsi"), 1), "Relative strength; not a trade signal"),
                ("Moving Average", f.number(ma.get("value")), "Window: " + f.text(ma_inputs.get("window")) + " bars · " + f.text(ma_inputs.get("period"))),
                ("MACD", f.number(macd_values.get("macd"), 3), "Price-derived value; currency not inferred"),
                ("MACD signal", f.number(macd_values.get("signal"), 3), "Observed signal line"),
                ("MACD histogram", f.number(macd_values.get("histogram"), 3), "Observed histogram value"),
                ("Annualized volatility", f.percentage(km.get("annualized_volatility")), "Historical annualized risk"),
                ("Maximum drawdown", f.percentage(km.get("max_drawdown")), "Historical peak-to-trough decline"),
            ], caption="Table values are copied from existing metrics and sourced tool observations. Chart series are separately derived from the acquired history; report values are unchanged."))
            with st.expander("Technical narrative & input provenance"):
                show_text(report.get("technical_analysis"))
                st.json(result.technical)
        with financial:
            st.info("Financial trends unavailable: current tools expose single-period snapshots, without a comparable multi-period series. No financial or valuation history is invented.")
            st.markdown("#### Financial snapshot")
            html(c.metric_grid([
                ("Revenue", f.compact_number(km.get("revenue")), "Statement currency: N/A"),
                ("Net Income", f.compact_number(km.get("net_income")), "Statement currency: N/A"),
                ("EBITDA", f.compact_number(km.get("ebitda")), "Statement currency: N/A"),
                ("Free Cash Flow", f.compact_number(km.get("free_cash_flow")), "Statement currency: N/A"),
            ]))
            st.caption("K / M / B / T scale the reported amounts only. Statement currency is not supplied by the current report contract; it is not inferred from the quote currency.")
            html(c.table(["Balance / earnings field", "Reported value"], [
                ("Total debt", f.compact_number(km.get("total_debt"))),
                ("Cash", f.compact_number(km.get("cash"))),
                ("EPS", f.number(km.get("eps"))),
            ], caption="Currency unavailable. Financial periods may be unknown or mixed; see input metadata below."))
            st.markdown("#### Valuation")
            html(c.metric_grid([
                ("P/E", f.multiple(km.get("pe")), "Price / earnings"),
                ("EV / EBITDA", f.multiple(km.get("ev_ebitda")), "Enterprise value / EBITDA"),
                ("FCF Yield", f.percentage(km.get("fcf_yield")), "Observed yield; no valuation signal"),
                ("DCF / Share", f.number(km.get("dcf_intrinsic_value")), "Currency: N/A · requires confirmed inputs"),
            ]))
            with st.expander("Financial periods, valuation inputs and assumptions"):
                show_text(report.get("financial_analysis"))
                show_text(report.get("valuation_analysis"))
                st.json({"financial_metadata": km.get("financial_metadata", {}),
                         "valuation_metadata": km.get("valuation_metadata", {})})
            st.caption("Missing DCF remains N/A. Unknown cash-flow semantics cannot support a DCF estimate.")
        with risks:
            chart_ui.risk(chart_view, result)
            drawdown = result.technical.get("calculate_drawdown") or {}
            dd = drawdown.get("value") if isinstance(drawdown.get("value"), dict) else {}
            html(c.metric_grid([
                ("Annualized Volatility", f.percentage(km.get("annualized_volatility")), metric_basis(result, "calculate_volatility")),
                ("Max Drawdown", f.percentage(km.get("max_drawdown")), metric_basis(result, "calculate_drawdown")),
                ("Current Drawdown", f.percentage(dd.get("current_drawdown")), metric_basis(result, "calculate_drawdown")),
            ]))
            show_text(report.get("risk_analysis"))
            st.markdown("#### Bear Case")
            html(c.bullet_list(report.get("bear_case")))
            st.markdown("#### Uncertainties")
            html(c.bullet_list(report.get("uncertainty")))
        with execution:
            trace_ui.render(result)
        with evidence:
            trace_ui.evidence(result)
            chart_ui.evidence(history)
            chart_ui.consistency(result, history)
            if result.sources:
                rows = []
                for item in result.sources:
                    inputs = item.get("inputs") or {}
                    rows.append((item.get("source"), item.get("tool"),
                                 item.get("data_period") or item.get("period") or inputs.get("period") or "unknown",
                                 f.timestamp(item.get("timestamp")), f.timestamp(item.get("as_of"))))
                html(c.table(["Source", "Data / tool", "Period", "Retrieved at", "Market as-of"], rows,
                             caption="Collected observation sources only. N/A means unavailable; unknown periods are not inferred."))
            else:
                st.info("N/A — no sourced observations.")
            with st.expander("Source metadata & valuation provenance"):
                st.json({"sources": result.sources, "financial_metadata": km.get("financial_metadata", {}),
                         "valuation_metadata": km.get("valuation_metadata", {})})
            with st.expander("Recorded tool execution attempts"):
                show_text(", ".join(result.tool_calls) or "None")
                st.caption("A recorded attempt may fail; it is not proof that data was obtained. This is not a live Agent trace.")
            html(c.bullet_list(report.get("uncertainty")))
    with st.expander("Full Research Report"):
        st.markdown(result.markdown)  # Existing sanitized Markdown; HTML is disabled.
    with st.expander("Developer details · structured JSON"):
        st.json(report)


def render_settings(mode, config):
    with st.sidebar:
        st.markdown("### Terminal Settings")
        st.caption("Single-stock research · local session")
        with st.expander("Advanced Settings"):
            if mode == "Demo":
                st.write("Fixed scripted tool sequence through LangGraph. No autonomous LLM decisions, real LLM calls or financial API requests.")
                st.write("Synthetic Mock data is generated for the selected symbol. USD is used even for A-share codes; the sample is not market-specific.")
            else:
                if config:
                    show_text(adapter._sanitize(f"LLM: {config.llm_provider} / {config.model}"))
                    st.caption(f"Limits: {config.max_iterations} LLM steps · {config.deadline:g}s run · {config.llm_timeout:g}s LLM · {config.tool_timeout:g}s tool. No automatic retries.")
                st.write("Use STOCKMIND_LLM_PROVIDER / STOCKMIND_LLM_MODEL and the matching OPENAI_API_KEY or ANTHROPIC_API_KEY in the server environment or local .env. Restart after configuration changes. Never paste keys into the page.")
                st.caption("Cost depends on model, endpoint and token usage; it cannot be reliably estimated here. Limits are not a monetary cap.")
                st.caption("Six-digit A-share codes require AkShare. Real means external requests, not guaranteed live quotes. No Mock fallback.")
        with st.expander("Coverage & data policy"):
            st.write("Existing US and Shanghai/Shenzhen stock syntax only. A-share leading zeros are preserved. Financial data and valuation coverage depend on the selected provider.")
            st.write("Reports use tool observations. Missing fields remain N/A; unknown financial periods are disclosed. P3-E real LLM E2E and A-share historical acceptance are still pending.")
        st.caption("For research and educational purposes only. Not financial advice.")


def main():
    st.set_page_config(page_title="StockMind | Research Terminal", layout="wide", initial_sidebar_state="collapsed")
    load_dotenv(ROOT / ".env", override=False)
    st.markdown("<style>" + stylesheet() + "</style>", unsafe_allow_html=True)
    html(c.header(st.session_state.get("mode", "Demo")))
    busy = st.session_state.get("busy", False) or bool(st.session_state.get("pending"))
    config = None
    with st.container(key="research_controls"):
        st.caption("RESEARCH CONTROLS · Set the scope, then run the Agent")
        symbol_col, mode_col, provider_col, action_col = st.columns([1.25, 1.3, 1.15, 1], vertical_alignment="bottom")
        with symbol_col:
            st.text_input("Stock Symbol", value="AAPL", placeholder="AAPL / 600519 / 000001",
                          key="symbol", on_change=clear_result, disabled=busy)
        with mode_col:
            mode = st.radio("Execution Mode", ["Demo", "Real"], horizontal=True, key="mode", on_change=clear_result, disabled=busy)
        with provider_col:
            if mode == "Real":
                st.selectbox("Financial Provider", ["yfinance", "akshare"], key="provider", on_change=clear_result, disabled=busy)
            else:
                st.caption("DATA PROVIDER")
                st.write("Mock · offline")
        blocked = False
        if mode == "Demo":
            st.caption(adapter.DEMO_NOTICE + " Fixed scripted sequence; no autonomous LLM decisions or real requests.")
        else:
            request = adapter.ResearchRequest(st.session_state["symbol"], "Real", st.session_state["provider"])
            config, reasons = adapter.real_configuration(request)
            for reason in reasons:
                st.warning(reason)
            st.caption("Real Mode sends external requests and may incur LLM charges. Review model and limits in Advanced Settings (sidebar).")
            confirmed = st.checkbox("I confirm real requests and potential LLM charges for this run.", key="confirmation", disabled=busy)
            blocked = bool(reasons) or not confirmed
            if blocked:
                st.info("Preflight blocked — no Agent run has started for this request.")
        with action_col:
            st.button("Run Research", type="primary", on_click=queue_submission, disabled=busy or blocked, use_container_width=True)
    render_settings(mode, config)
    pending = st.session_state.pop("pending", None)
    if pending:
        submission_id, request, confirmed = pending
        with st.spinner("Research in progress — executing the existing Agent workflow…"):
            adapter.execute_once(st.session_state, submission_id, request,
                                 confirmed=confirmed, runner=adapter.run_analysis)
        st.rerun()
    result = st.session_state.get("result")
    if result:
        render_result(result)
    elif busy:
        st.info("Research in progress. No additional request has been started.")
    else:
        html(c.empty_state())
    html('<footer class="sm-footer">StockMind / Research Terminal · For research and educational purposes only. Not financial advice.</footer>')


if __name__ == "__main__":
    main()
