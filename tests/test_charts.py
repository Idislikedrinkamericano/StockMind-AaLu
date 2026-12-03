"""Inspect actual Plotly traces and data, without browsers or external services."""
import json
import socket

import pytest

from app.ui import charts, chart_theme, chart_ui
from app.ui.chart_data import select_window
from tests.test_chart_data import extract, history_observation, modify


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("Pure chart builders cannot access financial services")
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr("app.tools.providers.YFinanceMarketDataProvider.get_historical_prices", forbidden)
    monkeypatch.setattr("app.tools.providers.AkShareMarketDataProvider.get_historical_prices", forbidden)
    monkeypatch.setattr("app.tools.providers.MockMarketDataProvider.get_historical_prices", forbidden)


def test_candles_and_volume_preserve_exact_observations():
    data = extract()
    fig = charts.market_figure(select_window(data))
    candle, ma, volume = fig.data
    assert candle.type == "candlestick" and volume.type == "bar" and ma.type == "scatter"
    assert list(candle.x) == [b.date for b in data.bars]
    for key in ("open", "high", "low", "close"):
        assert list(getattr(candle, key)) == [getattr(b, key) for b in data.bars]
    assert list(volume.y) == [b.volume for b in data.bars] and volume.y[0] == 0
    assert volume.x == candle.x and fig.layout.xaxis.matches == "x2"
    assert ma.y == data.series["ma20"] and ma.line.dash == "dash"
    assert fig.layout.xaxis.rangeslider.visible is False
    assert "currency unknown" in fig.layout.yaxis.title.text
    assert "unit unknown" in fig.layout.yaxis2.title.text


def test_partial_volume_gaps_stay_none():
    data = extract(modify(history_observation(), lambda p: p["bars"][1].update(volume=None)))
    volume = charts.market_figure(select_window(data)).data[-1]
    assert volume.type == "bar" and volume.y[:3] == (0, None, 200)


def test_close_fallback_does_not_construct_ohlc_or_missing_volume():
    obs = modify(history_observation(), lambda p: [b.update(open=None, high=None, low=None, volume=None) for b in p["bars"]])
    data = extract(obs)
    fig = charts.market_figure(select_window(data))
    assert all(trace.type == "scatter" for trace in fig.data)
    assert list(fig.data[0].y) == [b.close for b in data.bars]
    assert not fig.data[0].connectgaps


def test_single_close_has_marker_but_no_invented_indicator():
    data = extract(modify(history_observation(1), lambda p: p["bars"][0].update(open=None, volume=None)))
    fig = charts.market_figure(select_window(data))
    assert len(fig.data) == 1 and len(fig.data[0].x) == 1 and "markers" in fig.data[0].mode


def test_known_currency_is_exact_not_converted():
    data = extract(history_observation(currency="CNY", volume_unit="lots"))
    fig = charts.market_figure(select_window(data))
    assert fig.layout.yaxis.title.text == "Price · CNY"
    assert fig.layout.yaxis2.title.text == "Volume · lots"
    assert fig.data[0].close[-1] == data.bars[-1].close


def test_rsi_references_and_warmup_match_validated_series():
    data = extract()
    fig = charts.rsi_figure(select_window(data))
    assert fig.data[0].y == data.series["rsi14"]
    assert fig.data[0].y[:14] == (None,) * 14
    assert fig.layout.yaxis.range == (0, 100)
    assert [shape.y0 for shape in fig.layout.shapes] == [30, 70]
    assert "not trade signals" in fig.layout.title.text


def test_macd_three_series_signs_and_initialization():
    data = extract()
    fig = charts.macd_figure(select_window(data))
    assert [trace.type for trace in fig.data] == ["bar", "scatter", "scatter"]
    for trace, key in zip(fig.data, ("histogram", "macd", "signal")):
        assert trace.y == data.series[key] and trace.y[:34] == (None,) * 34
        assert list(trace.x) == [b.date for b in data.bars]
    assert fig.data[2].line.dash == "dash"
    assert "12/26/9" in fig.layout.meta["derivation"]


def test_returns_keep_original_base_after_display_crop():
    data = extract()
    view = select_window(data, "1M")
    fig = charts.return_figure(view)
    assert data.bars[0].date in fig.layout.title.text
    assert fig.data[0].y == data.series["price_return"][view.start:]
    assert fig.data[0].y[0] != 0 and fig.layout.yaxis.tickformat == ".0%"


def test_drawdown_is_negative_history_not_a_risk_forecast():
    data = extract()
    view = select_window(data, "1M")
    fig = charts.drawdown_figure(view)
    assert fig.data[0].y == data.series["drawdown"][view.start:]
    assert all(v <= 0 for v in fig.data[0].y)
    assert fig.data[0].fill == "tozeroy" and fig.data[0].line.color == chart_theme.NEGATIVE
    assert "Historical drawdown" in fig.layout.title.text


@pytest.mark.parametrize("builder", [charts.market_figure, charts.rsi_figure, charts.macd_figure, charts.return_figure, charts.drawdown_figure])
def test_theme_provenance_demo_label_dates_and_json(builder):
    data = extract()
    view = select_window(data)
    fig = builder(view)
    assert fig.layout.paper_bgcolor == "#131C2B" and fig.layout.font.color == "#F1F5F9"
    assert fig.layout.xaxis.gridcolor == "#263244" and fig.layout.autosize
    assert "AAPL" in fig.layout.title.text
    assert fig.layout.meta["source"] == "mock" and fig.layout.meta["mode"] == "Demo"
    assert "Synthetic data" in fig.layout.meta["data_label"] and "Not live market data" in fig.layout.meta["data_label"]
    assert fig.layout.meta["observation_ref"] == "observations[0]:get_historical_prices"
    assert fig.layout.meta["observed_start"] == "2025-01-01" and fig.layout.meta["observed_end"] == "2025-04-10"
    assert fig.layout.uirevision == data.run_id + ":All Available"
    json.dumps(fig.to_plotly_json(), allow_nan=False)


@pytest.mark.parametrize("builder", [charts.market_figure, charts.rsi_figure, charts.macd_figure, charts.return_figure, charts.drawdown_figure])
def test_unavailable_is_not_an_empty_fake_chart(builder):
    assert builder(select_window(extract(history_observation(0)))) is None


def test_real_fixture_metadata_is_never_labelled_demo():
    data = extract(history_observation(source="yfinance"), mode="Real", provider="yfinance")
    fig = charts.market_figure(select_window(data))
    assert "Real research" in fig.layout.meta["data_label"] and "Synthetic" not in fig.layout.meta["data_label"]


def test_dynamic_axis_metadata_is_escaped():
    data = extract(history_observation(volume_unit='<img src=x onerror="alert(1)">'))
    fig = charts.market_figure(select_window(data))
    assert "<img" not in fig.layout.yaxis2.title.text and "&lt;img" in fig.layout.yaxis2.title.text


@pytest.mark.parametrize("builder", [charts.market_figure, charts.rsi_figure, charts.macd_figure, charts.return_figure, charts.drawdown_figure])
def test_range_change_resets_plotly_zoom_without_changing_run_identity(builder):
    data = extract()
    complete = builder(select_window(data))
    month = builder(select_window(data, "1M"))
    rerun = builder(select_window(data, "1M"))
    assert complete.layout.uirevision != month.layout.uirevision == rerun.layout.uirevision
    assert complete.layout.meta["run_id"] == month.layout.meta["run_id"] == data.run_id
    assert month.layout.meta["display_range"] == "1M"
    assert len(month.data[0].x) < len(complete.data[0].x)


def test_bound_history_cannot_be_reused_by_another_result():
    from app.ui.adapter import AnalysisResult
    data = extract()
    result = AnalysisResult("AAPL", "Demo", "partial", run_id="run-a", history=data)
    assert chart_ui.current_history(result) is data
    for field, value in (("symbol", "MSFT"), ("mode", "Real"), ("run_id", "run-b")):
        old = getattr(result, field)
        setattr(result, field, value)
        assert chart_ui.current_history(result) is None
        setattr(result, field, old)
