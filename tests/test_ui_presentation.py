"""Pure offline tests of display formats, provenance mapping and HTML safety."""
import copy
import json
from html.parser import HTMLParser
from pathlib import Path
import tomllib

import pytest

from app.graph.workflow import _grounded_or_no_data_report
from app.ui import adapter, components as c, formatting as f
from app.ui.theme import stylesheet
from tests.test_ui_adapter import state_for


@pytest.mark.parametrize("value,expected", [(1234.5, "1,234.50"), (0, "0.00"), (-12.34, "-12.34"),
                                          (None, "N/A"), (float("nan"), "N/A"), (float("inf"), "N/A"),
                                          (-float("inf"), "N/A"), (True, "N/A"), ("123", "N/A"), (10**1000, "N/A")])
def test_numbers(value, expected):
    assert f.number(value) == expected


@pytest.mark.parametrize("value,currency,expected", [(12.5, "USD", "12.50 USD"), (12.5, "CNY", "12.50 CNY"),
                                                   (0, "USD", "0.00 USD"), (12.5, None, "12.50"),
                                                   (None, "USD", "N/A")])
def test_quote_currency_is_explicit_not_inferred(value, currency, expected):
    assert f.money(value, currency) == expected


@pytest.mark.parametrize("value,expected", [(0.1234, "+12.34%"), (-0.1234, "-12.34%"), (0, "0.00%"),
                                          (None, "N/A"), (float("nan"), "N/A"), (1e308, "N/A")])
def test_signed_percentages(value, expected):
    assert f.percentage(value, signed=True) == expected


@pytest.mark.parametrize("value,expected", [(1234, "1.23K"), (1e6, "1.00M"), (88.53e9, "88.53B"),
                                          (-21.04e9, "-21.04B"), (1e12, "1.00T"), (999, "999.00"),
                                          (0, "0.00"), (None, "N/A"), (float("inf"), "N/A")])
def test_financial_units_are_display_only(value, expected):
    assert f.compact_number(value) == expected


@pytest.mark.parametrize("value,expected", [(7.88, "7.88x"), (-2, "-2.00x"), (0, "0.00x"), (None, "N/A")])
def test_multiples(value, expected):
    assert f.multiple(value) == expected


@pytest.mark.parametrize("value,expected", [
    ("2026-11-27T08:30:15-08:00", "27 Nov 2026 · 16:30:15 UTC"),
    ("2026-11-27T16:30:15Z", "27 Nov 2026 · 16:30:15 UTC"),
    ("2026-11-27T08:30:15", "27 Nov 2026 · 08:30:15 (timezone unknown)"),
    ("2026-11-26", "26 Nov 2026"), (None, "N/A"), ("unknown", "N/A"),
    ("", "N/A"), ("2026-99-99", "N/A"), ("<script>x</script>", "N/A"),
])
def test_timezones_and_unknown_dates(value, expected):
    assert f.timestamp(value) == expected


def test_color_is_return_direction_only():
    assert [f.return_tone(v) for v in (0.1, -0.1, 0, None, float("nan"))] == ["positive", "negative", "neutral", "neutral", "neutral"]
    assert 'sm-positive' not in c.metric_grid([("RSI", "80", "No signal"), ("P/E", "7x", "No signal")])


class Tags(HTMLParser):
    def __init__(self):
        super().__init__(); self.tags = []; self.attributes = []; self.visible = []
    def handle_starttag(self, tag, attrs):
        self.tags.append(tag); self.attributes.extend(attrs)
    def handle_data(self, value):
        self.visible.append(value)


@pytest.mark.parametrize("attack", ['<script>alert(1)</script>', '<img src=x onerror="alert(1)">',
                                  '</td><iframe src="javascript:alert(1)">', 'AMD & "quotes" < 5', '来源 café <b>test</b>'])
def test_all_dynamic_component_slots_escape_untrusted_text(attack):
    markup = "".join([
        c.header(attack), c.research_heading(attack, attack, attack), c.prose(attack), c.bullet_list([attack]),
        c.metric_grid([(attack, attack, attack, attack)]), c.table([attack], [[attack]], caption=attack),
    ])
    parser = Tags(); parser.feed(markup)
    assert not {"script", "img", "iframe"} & set(parser.tags)
    assert not any(key.startswith("on") or key in {"src", "href"} for key, _ in parser.attributes)
    assert attack in "".join(parser.visible)
    assert "sm-neutral" in markup  # attacker-controlled CSS class is not used


def test_design_system_is_local_dark_and_packaged():
    root = Path(__file__).resolve().parents[1]
    theme = tomllib.loads((root / ".streamlit/config.toml").read_text())["theme"]
    assert theme["base"] == "dark" and theme["backgroundColor"] == "#0B1019"
    css = stylesheet()
    assert "tabular-nums" in css and "@media" in css and "auto-fit" in css
    assert "overflow-wrap: anywhere" in css and "#38D6B4" in css
    assert "url(" not in css and "@import" not in css
    assert "styles.css" in tomllib.loads((root / "pyproject.toml").read_text())["tool"]["setuptools"]["package-data"]["app.ui"]


def add_observation(state, tool, metric, value, ticker="AAPL", source="offline-fixture"):
    state["observations"].append({"tool": tool, "args": {"ticker": ticker}, "result": json.dumps({
        "metric": metric, "value": value, "inputs": {"ticker": ticker, "period": "3mo", "window": 20},
        "source": source, "timestamp": "2026-01-02T12:00:00Z",
    })})


def test_observed_technical_values_are_copied_without_recalculation():
    state = state_for()
    add_observation(state, "calculate_ma", "moving_average", 101.125)
    add_observation(state, "calculate_macd", "macd", {"macd": 0.125, "signal": 0.25, "histogram": -0.125})
    add_observation(state, "calculate_drawdown", "drawdown", {"max_drawdown": -0.2, "current_drawdown": 0})
    state["final_output"] = _grounded_or_no_data_report(state, "AAPL")
    before = copy.deepcopy(state)
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state, [])
    assert result.technical["calculate_ma"]["value"] == 101.125
    assert result.technical["calculate_macd"]["value"]["histogram"] == -0.125
    assert result.technical["calculate_drawdown"]["value"]["current_drawdown"] == 0
    assert result.technical["calculate_ma"]["inputs"]["window"] == 20
    assert result.technical["calculate_ma"]["source"] == "offline-fixture"
    assert state == before
    assert result.report == before["final_output"].model_dump(mode="json")


@pytest.mark.parametrize("ticker,source,metric", [("MSFT", "offline-fixture", "moving_average"),
                                                ("AAPL", None, "moving_average"), ("AAPL", "offline-fixture", "wrong_metric")])
def test_unsourced_mismatched_or_wrong_ticker_extra_metrics_are_not_shown(ticker, source, metric):
    state = state_for()
    add_observation(state, "calculate_ma", metric, 999999, ticker, source)
    state["final_output"] = _grounded_or_no_data_report(state, "AAPL")
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state, [])
    assert "calculate_ma" not in result.technical


def test_first_matching_observation_and_missing_technical_values_remain_consistent():
    state = state_for()
    assert not adapter.map_state(adapter.ResearchRequest("AAPL"), state, []).technical
    add_observation(state, "calculate_ma", "moving_average", 0)
    add_observation(state, "calculate_ma", "moving_average", 100)
    state["final_output"] = _grounded_or_no_data_report(state, "AAPL")
    result = adapter.map_state(adapter.ResearchRequest("AAPL"), state, [])
    assert result.technical["calculate_ma"]["value"] == 0
