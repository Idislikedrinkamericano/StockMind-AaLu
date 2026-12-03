"""Offline fixtures verify display data semantics, not real provider availability."""
import copy
import json
import math
import socket
from dataclasses import asdict
from datetime import date, timedelta

import pytest

from app.tools import analysis
from app.ui import adapter
from app.ui.chart_data import MAX_BARS, MAX_PAYLOAD_CHARS, extract_history, select_window, range_options


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("Chart extraction must not access network, provider or model factories")
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr(adapter, "get_chat_model", forbidden)
    monkeypatch.setattr(adapter, "get_data_provider", forbidden)


def history_observation(n=100, **overrides):
    # Fixed synthetic test prices; never part of the displayed production Demo.
    bars = []
    for i in range(n):
        close = 100 + 0.2 * i + (i % 9 - 4) * 1.3
        bars.append(dict(date=(date(2025, 1, 1) + timedelta(days=i)).isoformat(),
                         open=close + 0.5, high=close + 2, low=close - 2, close=close, volume=i * 100))
    payload = {"ticker": "AAPL", "source": "mock", "timestamp": "2025-06-01T00:00:00Z",
               "period": "6mo", "interval": "1d", "bars": bars, **overrides}
    return dict(tool="get_historical_prices", args={"ticker": "AAPL", "period": "6mo", "interval": "1d"},
                result=json.dumps(payload))


def modify(observation, change):
    result = copy.deepcopy(observation)
    payload = json.loads(result["result"])
    change(payload)
    result["result"] = json.dumps(payload)
    return result


def extract(observation=None, **kwargs):
    return extract_history([history_observation() if observation is None else observation],
                           **{"symbol": "AAPL", "mode": "Demo", "provider": "mock", "run_id": "run-a", **kwargs})


def test_valid_ohlcv_preserves_actual_prices_units_source_and_unknown_metadata():
    obs = history_observation()
    original = copy.deepcopy(obs)
    data = extract(obs)
    assert data.status == "available" and data.has_ohlc and len(data.bars) == 100
    assert asdict(data.bars[0]) == json.loads(obs["result"])["bars"][0]
    assert data.source == "mock" and data.observation_ref == "observations[0]:get_historical_prices"
    assert data.retrieved_at == "2025-06-01T00:00:00Z" and data.frequency == "1d"
    assert data.currency is None and data.adjustment_basis is None and data.volume_unit is None
    assert data.provenance()["observed_end"] == "2025-04-10"
    assert data.market == "US" and obs == original
    json.dumps(asdict(data), allow_nan=False)


def test_explicit_metadata_is_retained_without_conversion():
    data = extract(history_observation(currency="CNY", adjustment_basis="qfq", volume_unit="lots", note="Fixture source note"))
    assert (data.currency, data.adjustment_basis, data.volume_unit, data.source_note) == ("CNY", "qfq", "lots", "Fixture source note")
    assert data.bars[1].volume == 100  # No lots-to-shares conversion.


@pytest.mark.parametrize("close_only", [True, False])
def test_incomplete_or_inconsistent_ohlc_downgrades_to_observed_close(close_only):
    def change(p):
        if close_only:
            for bar in p["bars"]:
                for key in ("open", "high", "low"):
                    bar.pop(key)
        else:
            p["bars"][3]["high"] = 1
    obs = modify(history_observation(), change)
    data = extract(obs)
    assert data.status == "partial" and not data.has_ohlc
    assert all(b.open is None and b.high is None and b.low is None for b in data.bars)
    assert [b.close for b in data.bars] == [b["close"] for b in json.loads(obs["result"])["bars"]]
    assert "Close only" in " ".join(data.warnings)


@pytest.mark.parametrize("value", [None, float("nan"), float("inf"), -1, True, "100"])
def test_volume_gaps_never_become_zero(value):
    obs = modify(history_observation(), lambda p: p["bars"][2].update(volume=value))
    data = extract(obs)
    assert data.has_ohlc and data.bars[2].volume is None
    assert data.bars[0].volume == 0  # A real zero is preserved.
    assert data.bars[1].volume == 100 and len(data.bars) == 100
    assert "Volume gaps" in " ".join(data.warnings)


def test_all_missing_volume_keeps_prices():
    obs = modify(history_observation(), lambda p: [b.pop("volume") for b in p["bars"]])
    data = extract(obs)
    assert data.has_ohlc and all(b.volume is None for b in data.bars)


@pytest.mark.parametrize("value", ["bad", "2025-02-30", None, 20250101, "2025-01-01T09:30:00Z"])
def test_invalid_dates_reject_whole_series(value):
    data = extract(modify(history_observation(), lambda p: p["bars"][1].update(date=value)))
    assert not data.bars and data.status == "unavailable" and "invalid date" in data.reason


def test_disordered_dates_are_sorted_with_disclosure():
    data = extract(modify(history_observation(), lambda p: p["bars"].reverse()))
    assert data.bars[0].date == "2025-01-01" and data.bars[-1].date == "2025-04-10"
    assert "sorted chronologically" in " ".join(data.warnings)
    assert data.series == extract().series


def test_duplicate_dates_are_rejected_even_if_values_equal():
    data = extract(modify(history_observation(), lambda p: p["bars"].append(p["bars"][0].copy())))
    assert not data.bars and "duplicate dates" in data.reason


@pytest.mark.parametrize("value", [0, -10, None, float("nan"), float("inf"), -float("inf"), True, "100", 10**400])
def test_invalid_close_rejects_entire_series_without_bridging_gaps(value):
    data = extract(modify(history_observation(), lambda p: p["bars"][20].update(close=value)))
    assert not data.bars and not data.series and "strictly positive" in data.reason


@pytest.mark.parametrize("key,value", [("open", float("nan")), ("high", float("inf")), ("low", -1), ("low", 10000)])
def test_invalid_ohlc_is_never_plotted_as_a_candle(key, value):
    data = extract(modify(history_observation(), lambda p: p["bars"][0].update({key: value})))
    assert not data.has_ohlc and len(data.bars) == 100


@pytest.mark.parametrize("n", [0, 1, 14, 19, 34])
def test_empty_single_and_insufficient_history(n):
    data = extract(history_observation(n))
    assert len(data.bars) == n
    if not n:
        assert data.status == "unavailable" and not data.series
    else:
        for key, minimum in (("ma20", 20), ("rsi14", 15), ("macd", 35), ("price_return", 2), ("drawdown", 2)):
            if n < minimum:
                assert all(v is None for v in data.series[key])
    if n <= 1:
        assert range_options(data) == ["All Available"]


@pytest.mark.parametrize("part", ["args", "payload", "bar", "inputs"])
def test_wrong_ticker_is_rejected_at_every_boundary(part):
    obs = history_observation()
    if part == "args":
        obs["args"]["ticker"] = "MSFT"
    elif part == "inputs":
        obs = modify(obs, lambda p: p.update(inputs={"ticker": "MSFT"}))
    else:
        obs = modify(obs, lambda p: (p if part == "payload" else p["bars"][0]).update(ticker="MSFT"))
    assert not extract(obs).bars


@pytest.mark.parametrize("kwargs,source", [({"mode": "Real", "provider": "yfinance"}, "mock"),
    ({"mode": "Demo"}, "yfinance"), ({"mode": "Real", "provider": "yfinance"}, "akshare/sina"),
    ({"mode": "Real", "provider": "unknown"}, "yfinance"), ({}, None)])
def test_mode_provider_source_mismatch_never_falls_back(kwargs, source):
    data = extract(modify(history_observation(), lambda p: p.update(source=source)), **kwargs)
    assert not data.bars and "source/provider/mode mismatch" in data.reason


def test_explicit_wrong_observation_mode_is_rejected():
    assert not extract(history_observation(mode="Real")).bars


@pytest.mark.parametrize("provider,source", [("yfinance", "yfinance"), ("akshare", "akshare/sina"), ("akshare", "akshare/eastmoney")])
def test_real_fixtures_require_the_selected_provider(provider, source):
    data = extract(modify(history_observation(), lambda p: p.update(source=source)), mode="Real", provider=provider)
    assert data.source == source and data.mode == "Real" and len(data.bars) == 100


@pytest.mark.parametrize("key,value", [("source", "yfinance"), ("currency", "USD"), ("interval", "1wk"),
                                      ("adjustment_basis", "qfq"), ("mode", "Real"), ("volume_unit", "lots")])
def test_mixed_row_metadata_is_rejected(key, value):
    data = extract(modify(history_observation(), lambda p: p["bars"][1].update({key: value})))
    assert not data.bars and "mixed identity" in data.reason


def test_unknown_frequency_is_not_inferred_and_intraday_is_unsupported():
    obs = history_observation()
    obs["args"].pop("interval")
    unknown = extract(modify(obs, lambda p: p.pop("interval")))
    assert unknown.bars and unknown.frequency is None
    intraday = extract(modify(obs, lambda p: p.update(interval="1m")))
    assert not intraday.bars and "date-based" in intraday.reason


def test_request_period_disagreement_is_rejected():
    assert not extract(modify(history_observation(), lambda p: p.update(period="1y"))).bars


def test_history_limit_is_explicit_and_never_silently_downsamples():
    data = extract(history_observation(MAX_BARS + 1))
    assert not data.bars and "2000-bar" in data.reason
    obs = history_observation()
    obs["result"] = " " * (MAX_PAYLOAD_CHARS + 1)
    assert "oversized" in extract(obs).reason


@pytest.mark.parametrize("raw", ["[]", "null", "bad json", "{}", None])
def test_malformed_observation_does_not_crash(raw):
    obs = history_observation()
    obs["result"] = raw
    assert extract(obs).status == "unavailable"


def test_first_history_only_no_stitching_and_errors_are_not_data():
    first = history_observation(30)
    second = history_observation(100)
    data = extract_history([first, second], symbol="AAPL", mode="Demo", provider="mock", run_id="one")
    assert len(data.bars) == 30 and data.observation_ref.startswith("observations[0]")
    first["result"] = json.dumps({"error": "Provider failed"})
    data = extract_history([first, second], symbol="AAPL", mode="Demo", provider="mock", run_id="two")
    assert len(data.bars) == 100 and data.observation_ref.startswith("observations[1]")


@pytest.mark.parametrize("n", [20, 35, 100])
def test_last_values_match_existing_financial_functions(n):
    data = extract(history_observation(n))
    closes = [b.close for b in data.bars]
    assert data.series["ma20"][-1] == pytest.approx(analysis.compute_ma(closes, 20))
    assert data.series["rsi14"][-1] == pytest.approx(analysis.compute_rsi(closes, 14))
    if n >= 35:
        expected = analysis.compute_macd(closes)
        for key in ("macd", "signal", "histogram"):
            assert round(data.series[key][-1], 6) == expected[key]
    expected = analysis.compute_drawdown(closes)
    assert round(-min(data.series["drawdown"]), 6) == expected["max_drawdown"]
    assert round(-data.series["drawdown"][-1], 6) == expected["current_drawdown"]
    assert data.series["price_return"][-1] == pytest.approx(closes[-1] / closes[0] - 1)


def test_exact_warmups_and_no_future_leakage():
    data = extract()
    prefix = extract(history_observation(55))
    for key, warmup in (("ma20", 19), ("rsi14", 14), ("macd", 34), ("signal", 34), ("histogram", 34)):
        assert data.series[key][:warmup] == (None,) * warmup
        assert data.series[key][warmup] is not None
    for key in data.series:
        assert data.series[key][:55] == prefix.series[key]
    # Explicit, independently known price return and past-only running peak.
    obs = modify(history_observation(4), lambda p: [b.update(close=c, open=c, high=c, low=c) for b, c in zip(p["bars"], [100, 120, 90, 110])])
    values = extract(obs).series
    assert values["drawdown"] == pytest.approx([0, 0, -0.25, -1/12])
    assert values["price_return"] == pytest.approx([0, .2, -.1, .1])


def test_display_crop_never_rebases_or_recomputes_indicators(monkeypatch):
    data = extract()
    monkeypatch.setattr(analysis, "compute_rsi_series", lambda *a: pytest.fail("Crop must not recompute"))
    view = select_window(data, "1M")
    assert view.bars[0].date == "2025-03-10" and view.bars[-1].date == "2025-04-10"
    for key in data.series:
        assert view.values(key) == data.series[key][view.start:]
    assert view.values("price_return")[0] != 0
    assert "Insufficient coverage" in select_window(data, "6M").notice
    assert select_window(data).bars == data.bars
    with pytest.raises(ValueError, match="Unknown chart"):
        select_window(data, "1Y")


def test_calendar_month_end_crop():
    obs = modify(history_observation(2), lambda p: [b.update(date=d) for b, d in zip(p["bars"], ["2024-02-29", "2024-03-31"])])
    view = select_window(extract(obs), "1M")
    assert view.start == 0 and "2024-02-29" in view.notice


def test_earliest_valid_iso_dates_do_not_underflow_range_selection():
    obs = modify(history_observation(2), lambda p: [b.update(date=d) for b, d in zip(p["bars"], ["0001-01-01", "0001-01-02"])])
    view = select_window(extract(obs), "6M")
    assert len(view.bars) == 2 and "0001-01-01" in view.notice


def test_volume_integer_precision_is_not_lost_in_extraction():
    original = 2**53 + 1
    data = extract(modify(history_observation(), lambda p: p["bars"][0].update(volume=original)))
    assert data.bars[0].volume == original and isinstance(data.bars[0].volume, int)


def test_demo_provider_identity_must_be_mock():
    assert not extract(provider="yfinance").bars


def test_extreme_finite_prices_never_emit_nonfinite_series():
    obs = modify(history_observation(40), lambda p: [b.update(close=1e-300 if i % 2 else 1e300,
        open=None, high=None, low=None) for i, b in enumerate(p["bars"])])
    data = extract(obs)
    assert data.bars
    assert all(v is None or math.isfinite(v) for seq in data.series.values() for v in seq)
    assert all(v is None for v in data.series["price_return"]) is False  # first price is large
    json.dumps(asdict(data), allow_nan=False)


def test_history_binding_and_report_metrics_are_not_modified(monkeypatch):
    from app.graph.workflow import _grounded_or_no_data_report
    from tests.test_ui_adapter import state_for
    state = state_for()
    state["observations"].append(history_observation())
    state["final_output"] = _grounded_or_no_data_report(state, "AAPL")
    before = state["final_output"].model_dump(mode="json")
    first = adapter.map_state(adapter.ResearchRequest("AAPL"), state, [])
    second = adapter.map_state(adapter.ResearchRequest("AAPL"), state, [])
    assert first.report == before == state["final_output"].model_dump(mode="json")
    assert first.history.belongs_to("AAPL", "Demo", first.run_id)
    assert not first.history.belongs_to("MSFT", "Demo", first.run_id)
    assert not first.history.belongs_to("AAPL", "Real", first.run_id)
    assert not first.history.belongs_to("AAPL", "Demo", second.run_id)
    assert first.history is not second.history


def test_chart_metadata_is_sanitized_before_session_storage(monkeypatch):
    from app.graph.workflow import _grounded_or_no_data_report
    from tests.test_ui_adapter import state_for
    secret = "offline-chart-secret-placeholder"
    monkeypatch.setenv("OPENAI_API_KEY", secret)
    state = state_for()
    state["observations"].append(history_observation(note=f"token={secret} https://user:password@example.invalid/private"))
    state["final_output"] = _grounded_or_no_data_report(state, "AAPL")
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state, [])
    data = json.dumps(asdict(result.history))
    assert secret not in data and "user:password" not in data and "https://" not in data


def test_numerical_failure_is_local_to_series(monkeypatch):
    def failed(*args):
        raise FloatingPointError("never show raw data")
    monkeypatch.setattr(analysis, "compute_rsi_series", failed)
    data = extract()
    assert data.bars and data.series["ma20"][-1] is not None
    assert all(v is None for v in data.series["rsi14"])
    assert "never show raw data" not in str(data)


def test_explicit_display_limit_accepts_maximum_without_downsampling():
    data = extract(history_observation(MAX_BARS))
    assert len(data.bars) == MAX_BARS and len(data.series["ma20"]) == MAX_BARS
    assert data.bars[0].date == "2025-01-01"
