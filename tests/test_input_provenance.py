"""Provenance is captured from consumed inputs, not from a second provider call."""
import hashlib
import json
import socket
from dataclasses import asdict, replace
from datetime import datetime, timezone

import pytest

from app.tools import analysis, providers
from app.tools.provenance import FINGERPRINT_VERSION, historical_input, history_fingerprint
from app.tools.technical import build_technical_tools
from app.ui import adapter
from app.ui.chart_data import select_window
from app.ui.consistency import comparison_rows
from tests.test_chart_data import extract


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.setattr(socket.socket, "connect", lambda *a, **kw: pytest.fail("No external requests"))
    monkeypatch.setattr(adapter, "get_chat_model", lambda *a, **kw: pytest.fail("No real model"))
    monkeypatch.setattr(adapter, "get_data_provider", lambda *a, **kw: pytest.fail("No real provider"))


class RecordedProvider(providers.MockMarketDataProvider):
    def __init__(self):
        super().__init__()
        self.calls = []
    def get_historical_prices(self, ticker, period, interval):
        history = super().get_historical_prices(ticker, period, interval)
        self.calls.append(history)
        return history


@pytest.mark.parametrize("name,period,metric,parameters", [
    ("calculate_ma", "3mo", "moving_average", {"window": 20}),
    ("calculate_rsi", "6mo", "rsi", {"window": 14}),
    ("calculate_macd", "6mo", "macd", {}),
    ("calculate_volatility", "1y", "annualized_volatility", {}),
    ("calculate_drawdown", "1y", "drawdown", {}),
])
def test_actual_history_input_metadata_hashes_and_results(name, period, metric, parameters):
    provider = RecordedProvider()
    tool = next(t for t in build_technical_tools(provider) if t.name == name)
    payload = json.loads(tool.invoke({"ticker": "AAPL", "period": period, **parameters}))
    assert len(provider.calls) == 1
    history = provider.calls[0]
    p = payload["input_provenance"]
    assert p["ticker"] == "AAPL" and p["source"] == "mock" and p["requested_period"] == period
    assert p["observed_start"] == history.bars[0].date and p["observed_end"] == history.bars[-1].date
    assert p["bar_count"] == len(history.bars) and p["frequency"] == "1d"
    assert p["retrieved_at"] == history.timestamp.isoformat()
    assert p["currency"] is None and p["adjustment_basis"] is None and p["volume_unit"] is None
    assert p["calculation"] == metric and p["input_fields"] == ["close"]
    assert p["fingerprint_algorithm"] == FINGERPRINT_VERSION and p["bars_retained"] is False
    assert "bars" not in p
    assert p["snapshot_sha256"] == history_fingerprint(history.bars)
    assert p["history_close_sha256"] == history_fingerprint(history.bars, close_only=True)
    used = history.bars[-20:] if name == "calculate_ma" else history.bars
    assert p["input_sha256"] == history_fingerprint(used, close_only=True)
    assert p["input_count"] == len(used) and p["input_start"] == used[0].date
    closes = [b.close for b in history.bars]
    expected = {"calculate_ma": lambda: analysis.compute_ma(closes, 20), "calculate_rsi": lambda: analysis.compute_rsi(closes, 14),
        "calculate_macd": lambda: analysis.compute_macd(closes), "calculate_volatility": lambda: analysis.compute_annualized_volatility(closes),
        "calculate_drawdown": lambda: analysis.compute_drawdown(closes)}[name]()
    assert payload["value"] == expected
    json.dumps(p, allow_nan=False)


def test_old_chart_fingerprint_bytes_are_unchanged_and_scopes_differ():
    history = extract()
    expected = hashlib.sha256(json.dumps([asdict(b) for b in history.bars], sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()
    assert history.fingerprint == expected
    assert history.fingerprint != history.close_fingerprint
    changed_volume = (replace(history.bars[0], volume=300), *history.bars[1:])
    assert history_fingerprint(changed_volume) != history.fingerprint
    assert history_fingerprint(changed_volume, close_only=True) == history.close_fingerprint
    changed_close = (replace(history.bars[0], close=200), *history.bars[1:])
    assert history_fingerprint(changed_close, close_only=True) != history.close_fingerprint
    assert history_fingerprint(tuple(reversed(history.bars)), close_only=True) != history.close_fingerprint
    for label in ("All Available", "1M", "3M", "6M"):
        assert select_window(history, label).history.fingerprint == expected


def test_metadata_and_other_tickers_do_not_change_shared_rng_or_forge_identity():
    provider = RecordedProvider()
    a = provider.get_historical_prices("AAPL", "6mo", "1d")
    b = provider.get_historical_prices("MSFT", "6mo", "1d")
    c = provider.get_historical_prices("AAPL", "1y", "1d")
    assert history_fingerprint(a.bars) != history_fingerprint(b.bars)
    assert history_fingerprint(a.bars) != history_fingerprint(c.bars)
    assert history_fingerprint(a.bars) == history_fingerprint(provider.get_historical_prices("AAPL", "6mo", "1d").bars)
    changed = a.model_copy(update={"timestamp": datetime(2020, 1, 1, tzinfo=timezone.utc), "source": "other"})
    pa = historical_input(a, "drawdown", {"peak": "running Close maximum"})
    pb = historical_input(changed, "drawdown", {"peak": "running Close maximum"})
    assert pa["input_sha256"] == pb["input_sha256"] and pa["source"] != pb["source"]
    # A hash alone excludes metadata and is not sufficient to join sources.


def test_provenance_failure_keeps_the_computed_result(monkeypatch):
    def broken(*a, **kw): raise ValueError("private provenance error")
    monkeypatch.setattr("app.tools.provenance.history_fingerprint", broken)
    provider = RecordedProvider()
    tool = next(t for t in build_technical_tools(provider) if t.name == "calculate_rsi")
    payload = json.loads(tool.invoke({"ticker": "AAPL", "period": "6mo", "window": 14}))
    assert len(provider.calls) == 1
    assert payload["value"] == analysis.compute_rsi([b.close for b in provider.calls[0].bars], 14)
    assert payload["input_provenance"]["status"] == "unavailable"
    assert "private provenance error" not in json.dumps(payload)


@pytest.mark.parametrize("mutation", ["missing", "scope", "hash", "algorithm", "source", "parameters", "execution", "incomplete"])
def test_ui_never_confirms_equal_numbers_without_matching_linked_input(mutation):
    result = adapter.run_analysis(adapter.ResearchRequest("AAPL"))
    source = next(s for s in result.sources if s["tool"] == "calculate_rsi")
    record = next(r for r in result.trace["tools"] if r["tool"] == "calculate_rsi")
    assert "fingerprints match" in next(r for r in comparison_rows(result, result.history) if r["metric"] == "RSI14")["assessment"]
    if mutation == "missing": source.pop("input_provenance")
    elif mutation == "execution": record["observation_ref"] = "observations[999]:calculate_rsi"
    elif mutation == "incomplete": result.trace["incomplete"] = True
    else:
        key, value = {"scope": ("input_scope", "ordered-date-OHLCV"), "hash": ("input_sha256", "0" * 64),
                      "algorithm": ("fingerprint_algorithm", "future-v2"), "source": ("source", "other"),
                      "parameters": ("parameters", {"window": 7})}[mutation]
        source["input_provenance"][key] = value
        record["input_provenance"][key] = value
    row = next(r for r in comparison_rows(result, result.history) if r["metric"] == "RSI14")
    assert "fingerprints match" not in row["assessment"] and "unconfirmed" in row["assessment"]


def test_matching_close_fingerprints_do_not_claim_matching_ohlcv_snapshots():
    result = adapter.run_analysis(adapter.ResearchRequest("AAPL"))
    source = next(s for s in result.sources if s["tool"] == "calculate_rsi")
    record = next(r for r in result.trace["tools"] if r["tool"] == "calculate_rsi")
    source["input_provenance"]["snapshot_sha256"] = record["input_provenance"]["snapshot_sha256"] = "0" * 64
    row = next(r for r in comparison_rows(result, result.history) if r["metric"] == "RSI14")
    assert "Close calculation input fingerprints match" in row["assessment"]
    assert "snapshot" not in row["assessment"]


def test_requested_and_returned_periods_are_distinct_metadata():
    history = RecordedProvider().get_historical_prices("AAPL", "1y", "1d")
    p = historical_input(history, "drawdown", {"peak": "running Close maximum"}, requested_period="6mo", requested_frequency="1d")
    assert p["requested_period"] == "6mo" and p["observed_period"] == "1y"
    assert p["bar_count"] == 365 and p["requested_frequency"] == p["frequency"] == "1d"
    unknown = historical_input(history, "drawdown", {"peak": "running Close maximum"})
    assert unknown["requested_period"] is None and unknown["requested_frequency"] is None
