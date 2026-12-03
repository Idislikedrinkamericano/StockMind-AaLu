"""Bounded, presentation-only history extracted from this run's observations.

No provider/client access, global cache, interpolation, or report mutation.
Daily/date-only history is supported; ambiguous histories are refused rather
than merged. Indicators are computed once over the complete validated history.
"""
from __future__ import annotations

import calendar
import hashlib
import json
import math
import re
from dataclasses import asdict, dataclass, field
from datetime import date
from typing import Any

import numpy as np

from app.tools import analysis
from app.tools.providers import normalize_stock_symbol
from app.ui.formatting import finite_number

MAX_BARS = 2000
MAX_PAYLOAD_CHARS = 2_000_000
SERIES = ("ma20", "rsi14", "macd", "signal", "histogram", "price_return", "drawdown")


@dataclass(frozen=True)
class HistoryBar:
    date: str
    close: float
    open: float | None = None
    high: float | None = None
    low: float | None = None
    volume: float | None = None


@dataclass(frozen=True)
class ChartHistory:
    symbol: str
    mode: str
    provider: str
    run_id: str
    market: str = "unknown"  # Symbol syntax classification, not currency inference.
    source: str | None = None
    observation_ref: str | None = None
    retrieved_at: str | None = None
    frequency: str | None = None
    requested_period: str | None = None
    currency: str | None = None
    adjustment_basis: str | None = None
    volume_unit: str | None = None
    source_note: str | None = None
    fingerprint: str | None = None
    close_fingerprint: str | None = None
    bars: tuple[HistoryBar, ...] = ()
    series: dict[str, tuple[float | None, ...]] = field(default_factory=dict)
    status: str = "unavailable"
    reason: str = "Historical data unavailable: this run did not obtain a usable history observation."
    warnings: tuple[str, ...] = ()

    @property
    def has_ohlc(self) -> bool:
        return bool(self.bars) and all(b.open is not None and b.high is not None and b.low is not None for b in self.bars)

    def belongs_to(self, symbol: str, mode: str, run_id: str) -> bool:
        return (self.symbol, self.mode, self.run_id) == (symbol, mode, run_id)

    def provenance(self) -> dict[str, Any]:
        return {
            "symbol": self.symbol, "market_syntax": self.market, "mode": self.mode,
            "provider": self.provider, "run_id": self.run_id,
            "source": self.source or "unknown", "observation_ref": self.observation_ref,
            "retrieved_at": self.retrieved_at or "unknown",
            "frequency": self.frequency or "unknown", "requested_period": self.requested_period or "unknown",
            "observed_start": self.bars[0].date if self.bars else None,
            "observed_end": self.bars[-1].date if self.bars else None,
            "currency": self.currency or "unknown", "adjustment_basis": self.adjustment_basis or "unknown",
            "volume_unit": self.volume_unit or "unknown", "source_note": self.source_note,
            "history_sha256": self.fingerprint, "close_sha256": self.close_fingerprint,
            "fingerprint_basis": "SHA-256 of normalized retained bars, sorted by date; excludes retrieval time. Not a provider attestation.",
            "bar_count": len(self.bars), "status": self.status, "reason": self.reason,
            "warnings": list(self.warnings),
            "derivation": "Computed from observed history only; report values are unchanged. MA20; Wilder RSI14; MACD 12/26/9 with first-price EMA initialization.",
        }


def history_fingerprint(bars: tuple[HistoryBar, ...], *, close_only: bool = False) -> str:
    """Hash normalized chart input, not metadata or a guessed scalar-tool history.

    Sorted-key compact JSON; full bars use date/open/high/low/close/volume,
    Close-only uses [date, float(close)]. Invalid OHLC/volume already withheld
    by extraction remain null. No timestamps, run IDs or provider defaults.
    """
    values = [[b.date, float(b.close)] for b in bars] if close_only else [asdict(b) for b in bars]
    return hashlib.sha256(json.dumps(values, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def _text(value: Any, limit: int = 300) -> str | None:
    return value.strip()[:limit] if isinstance(value, str) and value.strip() else None


def _day(value: Any) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("Date-only ISO history required")
    return date.fromisoformat(value).isoformat()


def _positive(value: Any) -> float | None:
    return float(value) if finite_number(value) and value > 0 else None


def derive_series(bars: tuple[HistoryBar, ...]) -> tuple[dict[str, tuple], tuple[str, ...]]:
    """Reuse production formulas. Warm-up reflects the scalar tool availability.

    MACD computes EMA from the first price but hides its first 34 values, matching
    compute_macd's 26+9 minimum. No window selection rebases these series.
    """
    closes = [b.close for b in bars]
    n = len(closes)
    result = {key: (None,) * n for key in SERIES}
    warnings = []

    def assign(names, compute):
        try:
            with np.errstate(over="raise", invalid="raise", divide="raise"):
                values = compute()
            if any(v is not None and not math.isfinite(v) for seq in values for v in seq):
                raise ValueError("Non-finite derived series")
            for name, values_ in zip(names, values):
                result[name] = tuple(values_)
        except (ValueError, OverflowError, FloatingPointError, ZeroDivisionError):
            warnings.append(" / ".join(names) + " unavailable: numerical input range exceeded.")

    assign(("ma20",), lambda: [[analysis.compute_ma(closes[i - 19:i + 1], 20) if i >= 19 else None for i in range(n)]])
    assign(("rsi14",), lambda: [analysis.compute_rsi_series(closes, 14)])
    if n >= 35:
        assign(("macd", "signal", "histogram"), lambda: [
            [None] * 34 + values[34:] for values in analysis.compute_macd_series(closes, 12, 26, 9)])
    if n >= 2:
        assign(("price_return",), lambda: [[p / closes[0] - 1 for p in closes]])
        assign(("drawdown",), lambda: [[(p - peak) / peak for p, peak in zip(closes, np.maximum.accumulate(closes))]])
    return result, tuple(warnings)


def extract_history(observations: list, *, symbol: str, mode: str, provider: str, run_id: str) -> ChartHistory:
    """Select the first non-error history observation; never stitch sources/runs.

    Input metadata must already be sanitized at the adapter boundary. Unknown
    metadata remains unknown; no quote-currency or provider-default inference.
    """
    metadata = dict(symbol=symbol, mode=mode, provider=provider, run_id=run_id)

    def unavailable(reason: str) -> ChartHistory:
        return ChartHistory(**metadata, reason=reason)

    try:
        normalized, market = normalize_stock_symbol(symbol)
    except ValueError:
        return unavailable("Historical data unavailable: invalid research symbol.")
    if normalized != symbol or mode not in {"Demo", "Real"} or (mode == "Demo" and provider != "mock"):
        return unavailable("Historical data unavailable: invalid research identity.")
    metadata["market"] = market
    observation, payload, index = None, None, None
    for i, item in enumerate(observations if isinstance(observations, list) else []):
        if not isinstance(item, dict) or item.get("tool") != "get_historical_prices":
            continue
        raw = item.get("result")
        if not isinstance(raw, str) or len(raw) > MAX_PAYLOAD_CHARS:
            return unavailable("Historical data unavailable: invalid or oversized observation payload.")
        try:
            candidate = json.loads(raw)
        except (ValueError, TypeError):
            return unavailable("Historical data unavailable: invalid observation JSON.")
        if not isinstance(candidate, dict):
            return unavailable("Historical data unavailable: invalid observation object.")
        if candidate.get("error"):
            continue
        observation, payload, index = item, candidate, i
        break
    if payload is None:
        return unavailable("Historical data unavailable: no successful history observation in this run.")
    args = observation.get("args")
    if not isinstance(args, dict) or any(not isinstance(t, str) or t.strip().upper() != symbol
                                        for t in (args.get("ticker"), payload.get("ticker"))):
        return unavailable("Historical data rejected: observation ticker does not match this research.")
    inputs = payload.get("inputs") or {}
    if not isinstance(inputs, dict) or (inputs.get("ticker") is not None and
            str(inputs["ticker"]).strip().upper() != symbol):
        return unavailable("Historical data rejected: input ticker does not match this research.")
    if payload.get("mode", mode) != mode:
        return unavailable("Historical data rejected: observation mode does not match this research.")
    source = _text(payload.get("source"))
    allowed_sources = {"mock"} if mode == "Demo" else {
        "yfinance": {"yfinance"}, "akshare": {"akshare/sina", "akshare/eastmoney"},
    }.get(provider, set())
    if source not in allowed_sources:
        return unavailable("Historical data rejected: missing source or source/provider/mode mismatch.")
    frequency = _text(payload.get("interval"))
    if frequency not in {None, "1d", "1wk", "1mo"}:
        return unavailable("Historical data unavailable: only date-based daily/weekly/monthly observations are supported.")
    if any(args.get(key) is not None and payload.get(key) is not None and args[key] != payload[key]
           for key in ("period", "interval")):
        return unavailable("Historical data rejected: request and observation period/frequency disagree.")
    currency = _text(payload.get("currency"))
    if currency and not re.fullmatch(r"[A-Z]{3}", currency):
        return unavailable("Historical data rejected: invalid currency metadata.")
    metadata.update(source=source, observation_ref=f"observations[{index}]:get_historical_prices",
                    retrieved_at=_text(payload.get("timestamp")), frequency=frequency,
                    requested_period=_text(payload.get("period")), currency=currency,
                    adjustment_basis=_text(payload.get("adjustment_basis")),
                    volume_unit=_text(payload.get("volume_unit")), source_note=_text(payload.get("note"), 1000))
    rows = payload.get("bars")
    if not isinstance(rows, list) or not rows:
        return unavailable("Historical data unavailable: empty or invalid history sequence.")
    if len(rows) > MAX_BARS:
        return unavailable(f"Historical data unavailable: exceeds the {MAX_BARS}-bar display limit; no downsampling was applied.")
    dates, bars, warnings = [], [], []
    bad_ohlc, missing_volume, invalid_volume = False, 0, 0
    for row in rows:
        if not isinstance(row, dict):
            return unavailable("Historical data rejected: invalid bar object.")
        for key, expected in (("ticker", symbol), ("source", source), ("mode", mode),
                              ("currency", currency), ("interval", frequency),
                              ("adjustment_basis", metadata["adjustment_basis"]),
                              ("volume_unit", metadata["volume_unit"])):
            if key in row and row[key] != expected:
                return unavailable("Historical data rejected: mixed identity, source or units within bars.")
        try:
            day = _day(row.get("date"))
        except (ValueError, TypeError):
            return unavailable("Historical data rejected: invalid date; no dates were invented or removed.")
        close = _positive(row.get("close"))
        if close is None:
            return unavailable("Historical data rejected: close prices must be finite and strictly positive; no gaps were bridged.")
        open_, high, low = (_positive(row.get(key)) for key in ("open", "high", "low"))
        if None in (open_, high, low) or not low <= min(open_, close) <= max(open_, close) <= high:
            bad_ohlc = True
        raw_volume = row.get("volume")
        volume = raw_volume if finite_number(raw_volume) else None
        if raw_volume is None:
            missing_volume += 1
        elif volume is None or volume < 0:
            invalid_volume += 1
            volume = None
        dates.append(day)
        bars.append(HistoryBar(day, close, open_, high, low, volume))
    if len(set(dates)) != len(dates):
        return unavailable("Historical data rejected: duplicate dates are ambiguous; the entire series was withheld.")
    if dates != sorted(dates):
        warnings.append("Observed rows sorted chronologically; no dates or prices were added.")
    bars.sort(key=lambda b: b.date)
    if bad_ohlc:
        bars = [HistoryBar(b.date, b.close, volume=b.volume) for b in bars]
        warnings.append("Incomplete or invalid OHLC: showing observed Close only; no candles were constructed.")
    if missing_volume or invalid_volume:
        warnings.append(f"Volume gaps retained: {missing_volume} missing, {invalid_volume} invalid. Zero volume remains a real observation.")
    series, numerical_warnings = derive_series(tuple(bars))
    warnings.extend(numerical_warnings)
    return ChartHistory(**metadata, bars=tuple(bars), series=series,
                        fingerprint=history_fingerprint(tuple(bars)),
                        close_fingerprint=history_fingerprint(tuple(bars), close_only=True),
                        status="partial" if warnings else "available", reason="", warnings=tuple(warnings))


@dataclass(frozen=True)
class ChartWindow:
    history: ChartHistory
    label: str
    start: int
    notice: str

    @property
    def bars(self) -> tuple[HistoryBar, ...]:
        return self.history.bars[self.start:]

    def values(self, name: str) -> tuple[float | None, ...]:
        return self.history.series.get(name, (None,) * len(self.history.bars))[self.start:]


def range_options(history: ChartHistory) -> list[str]:
    if len(history.bars) < 2:
        return ["All Available"]
    span = (date.fromisoformat(history.bars[-1].date) - date.fromisoformat(history.bars[0].date)).days
    return ["All Available"] + [label for label, minimum in (("1M", 0), ("3M", 31), ("6M", 92)) if span > minimum]


def select_window(history: ChartHistory, label: str = "All Available") -> ChartWindow:
    """Calendar-month display filter anchored to the last observed date, not today."""
    if label not in {"All Available", "1M", "3M", "6M"}:
        raise ValueError("Unknown chart display range")
    if not history.bars or label == "All Available":
        return ChartWindow(history, label, 0, "All validated observations; no resampling or interpolation.")
    end = date.fromisoformat(history.bars[-1].date)
    months = int(label[:-1])
    year, month0 = divmod(end.year * 12 + end.month - 1 - months, 12)
    cutoff = (date.min if year < 1 else date(year, month0 + 1,
              min(end.day, calendar.monthrange(year, month0 + 1)[1]))).isoformat()
    start = next(i for i, bar in enumerate(history.bars) if bar.date >= cutoff)
    notice = (f"Insufficient coverage for {label}: using available observations only."
              if history.bars[0].date > cutoff else f"Display from {cutoff}; no missing trading dates are filled.")
    return ChartWindow(history, label, start, notice + " Indicators retain their full-history basis.")
