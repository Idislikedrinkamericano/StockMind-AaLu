"""Run with: python -m streamlit run app/ui/streamlit_app.py"""
from __future__ import annotations

import math
import sys
import uuid
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.ui import adapter


def clear_result():
    st.session_state["result"] = None
    st.session_state["confirmation"] = False
    st.session_state.pop("pending", None)


def queue_submission():
    if st.session_state.get("busy"):
        return
    st.session_state["result"] = None
    st.session_state["pending"] = (
        uuid.uuid4().hex,
        adapter.ResearchRequest(st.session_state["symbol"], st.session_state["mode"],
                                st.session_state.get("provider", "yfinance")),
        st.session_state.get("confirmation", False),
    )
    # Confirmation is per submission, never a persistent authorization switch.
    st.session_state["confirmation"] = False


def show_text(value):
    st.write(value if value not in (None, "", "Not covered in this phase.") else "Not available")


def metric(label, value, *, percent=False):
    if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value):
        display = f"{value:.2%}" if percent else f"{value:,.2f}"
    else:
        display = "Not available"
    st.metric(label, display)


def render_result(result):
    labels = {"success": "Completed", "partial": "Partially completed", "restricted": "Upstream service restricted",
              "error": "Failed", "timeout": "Timed out", "no_data": "No usable data", "configuration": "Configuration required",
              "confirmation": "Confirmation required", "invalid": "Invalid stock symbol"}
    st.subheader("Analysis Status")
    label = labels.get(result.status, "Incomplete")
    if result.status == "success":
        st.success(label)
    elif result.status in {"partial", "restricted", "configuration", "confirmation"}:
        st.warning(label)
    else:
        st.error(label)
    st.caption(f"{result.symbol or 'No valid symbol'} · {result.mode} Mode · Agent status: {result.agent_status or 'not started'}")
    for message in result.messages:
        st.warning(message)
    if result.mode == "Demo":
        st.info(adapter.DEMO_NOTICE)
    if not result.report:
        return
    if result.status not in {"success", "partial"}:
        st.caption("The safe report below belongs to this incomplete run. It is not a successful analysis.")
    report, quote = result.report, result.quote
    km = report.get("key_metrics") or {}
    st.subheader("Research Summary")
    show_text(report.get("summary"))
    st.caption(f"Report generated at: {report.get('generated_at') or 'Not available'}")
    with st.container(border=True):
        columns = st.columns(4)
        with columns[0]:
            metric("Available price", km.get("price"))
            st.caption(f"Currency: {quote.get('currency') or 'Not available'}")
        with columns[1]:
            metric("RSI", km.get("rsi"))
        with columns[2]:
            metric("P/E", km.get("pe"))
        with columns[3]:
            metric("Annualized volatility", km.get("annualized_volatility"), percent=True)
    market, technical, financial, risks, sources = st.tabs([
        "Market Data", "Technical Indicators", "Fundamentals & Valuation", "Risk Assessment", "Sources & Limitations"])
    with market:
        show_text(report.get("market_analysis"))
        for key, label in (("source", "Price source"), ("data_period", "Price type / period"),
                           ("as_of", "Market as-of date"), ("timestamp", "Data retrieved at")):
            st.write(f"**{label}:** {quote.get(key) or 'Not available'}")
        st.caption("Retrieval time is not the exchange quote time. A daily close is not a live quote.")
        if quote.get("note"):
            st.info(quote["note"])
        st.write(f"**Historical window:** {km.get('period') or 'Not available'}")
        st.markdown("#### Company news")
        show_text(report.get("news_analysis"))
    with technical:
        show_text(report.get("technical_analysis"))
        metric("Maximum drawdown", km.get("max_drawdown"), percent=True)
        st.caption("MA and MACD are shown only in the Agent's technical narrative when available; the UI computes no indicators.")
    with financial:
        show_text(report.get("financial_analysis"))
        show_text(report.get("valuation_analysis"))
        with st.expander("Financial periods, valuation inputs and assumptions"):
            st.json({"financial_metadata": km.get("financial_metadata", {}),
                     "valuation_metadata": km.get("valuation_metadata", {})})
        st.caption("Missing financial data is unavailable. Unknown cash-flow semantics do not support DCF.")
    with risks:
        show_text(report.get("risk_analysis"))
        show_text(report.get("conclusion"))
    with sources:
        st.write("Sources from collected observations (not a list of installed providers):")
        if result.sources:
            st.dataframe(result.sources, hide_index=True)
        else:
            st.info("Not available — no sourced observations.")
        st.write("**Recorded tool execution attempts:** " + (", ".join(result.tool_calls) or "None"))
        st.caption("A recorded attempt may fail; it is not proof that data was obtained.")
        for item in report.get("uncertainty", []):
            show_text(item)
    with st.expander("Full Report"):
        st.markdown(result.markdown)
        st.json(report)


def main():
    st.set_page_config(page_title="StockMind | Stock Research", layout="wide", initial_sidebar_state="expanded")
    load_dotenv(ROOT / ".env", override=False)
    st.markdown("""<style>
        .block-container { max-width: 1200px; padding-top: 2.4rem; }
        h1 { letter-spacing: -0.045em; }
        [data-testid="stMetricValue"] { font-size: 1.7rem; }
        [data-testid="stSidebar"] { border-right: 1px solid rgba(128,128,128,.15); }
        [data-testid="stSidebar"] h2 { letter-spacing: -.025em; }
    </style>""", unsafe_allow_html=True)
    busy = st.session_state.get("busy", False) or bool(st.session_state.get("pending"))
    with st.sidebar:
        st.markdown("## Research Settings")
        st.caption("Single-stock research workspace")
        st.text_input("Stock Symbol", value="AAPL", placeholder="AAPL / MSFT / 600519 / 000001",
                      key="symbol", on_change=clear_result, disabled=busy)
        mode = st.radio("Execution Mode", ["Demo", "Real"], key="mode", on_change=clear_result, disabled=busy)
        blocked = False
        if mode == "Demo":
            st.info(adapter.DEMO_NOTICE)
            st.caption("Fixed scripted tool sequence through LangGraph, using the existing synthetic Mock Provider. No autonomous LLM decisions or real requests.")
            st.caption("Supported symbol syntax follows existing US / A-share validation. Mock data uses USD and is not market-specific, including for A-share codes.")
        else:
            st.selectbox("Financial Provider", ["yfinance", "akshare"], key="provider", on_change=clear_result, disabled=busy)
            st.caption("Six-digit A-share codes require AkShare. Provider selection is explicit; no Mock fallback.")
            request = adapter.ResearchRequest(st.session_state["symbol"], "Real", st.session_state["provider"])
            config, reasons = adapter.real_configuration(request)
            for reason in reasons:
                st.warning(reason)
            if config:
                st.caption(adapter._sanitize(f"LLM: {config.llm_provider} / {config.model}"))
                st.caption(f"Limits: {config.max_iterations} LLM steps · {config.deadline:g}s run · {config.llm_timeout:g}s LLM · {config.tool_timeout:g}s tool. No automatic retries.")
            st.caption("Configure STOCKMIND_LLM_PROVIDER / STOCKMIND_LLM_MODEL and the matching OPENAI_API_KEY or ANTHROPIC_API_KEY in the server environment or local .env. Restart after configuration changes. Never paste keys here.")
            st.warning("Real requests may incur LLM charges. Cost depends on the configured model, endpoint and token usage; it cannot be estimated reliably here.")
            confirmed = st.checkbox("I confirm real requests and potential LLM charges for this run.", key="confirmation", disabled=busy)
            blocked = bool(reasons) or not confirmed
        st.button("Run Analysis", type="primary", on_click=queue_submission, disabled=busy or blocked)
        st.caption("Clicking Run Analysis is the only action that starts research.")
    st.caption(f"STOCK RESEARCH WORKSPACE  /  {mode.upper()} MODE")
    st.title("StockMind")
    st.markdown("### AI-Powered Stock Research Agent")
    st.write("Explore price action, financials and risks through a LangGraph workflow. Every report is assembled from tool observations, with missing evidence disclosed.")
    st.divider()
    pending = st.session_state.pop("pending", None)
    if pending:
        submission_id, request, confirmed = pending
        with st.spinner("Running research through the Agent…"):
            adapter.execute_once(st.session_state, submission_id, request,
                                 confirmed=confirmed, runner=adapter.run_analysis)
        st.rerun()
    result = st.session_state.get("result")
    if result:
        render_result(result)
    elif busy:
        st.info("Analysis in progress. No additional request has been started.")
    else:
        with st.container(border=True):
            st.subheader("Your research starts here")
            st.write("Run an analysis to view the research report.")
            st.caption("Choose a symbol and mode in Research Settings. Demo works without an API key.")
    st.divider()
    st.caption("For research and educational purposes only. Not financial advice.")


if __name__ == "__main__":
    main()
