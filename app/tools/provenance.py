"""Input identity only: no fetching, financial formulas, UI or authenticity claims."""
from __future__ import annotations

import hashlib
import json
from typing import Any

FINGERPRINT_VERSION = "stockmind-history-v1"
FIELDS = ("date", "close", "open", "high", "low", "volume")


def history_fingerprint(bars, *, close_only: bool = False) -> str:
    """Preserve P4-B2.1 bytes: ordered bars, compact sorted-key JSON, SHA-256.

    Callers keep actual computation order. The chart has already sorted dates;
    this function does not reorder a scalar tool's inputs. Excludes metadata.
    """
    values = ([[b.date, float(b.close)] for b in bars] if close_only else
              [{key: getattr(b, key, None) for key in FIELDS} for b in bars])
    return hashlib.sha256(json.dumps(values, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def historical_input(history, calculation: str, parameters: dict[str, Any], *, requested_period=None, requested_frequency=None) -> dict:
    """Describe the history already fetched by a tool; never retain full bars.

    MA consumes its last window closes; other existing indicators consume the
    full ordered Close series. Failure to describe inputs cannot fail a metric.
    """
    try:
        bars = history.bars
        used = bars[-parameters["window"]:] if calculation == "moving_average" else bars
        dates = [b.date for b in bars]
        return {
            "status": "recorded", "ticker": history.ticker, "source": history.source,
            "requested_period": requested_period, "observed_period": history.period,
            "requested_frequency": requested_frequency, "frequency": history.interval,
            "observed_start": min(dates) if dates else None,
            "observed_end": max(dates) if dates else None, "bar_count": len(bars),
            "currency": getattr(history, "currency", None),
            "adjustment_basis": getattr(history, "adjustment_basis", None),
            "volume_unit": getattr(history, "volume_unit", None),
            "retrieved_at": history.timestamp.isoformat() if history.timestamp else None,
            "fingerprint_algorithm": FINGERPRINT_VERSION,
            "snapshot_scope": "ordered-date-OHLCV", "snapshot_sha256": history_fingerprint(bars),
            "history_close_scope": "ordered-date-close-full-history",
            "history_close_sha256": history_fingerprint(bars, close_only=True),
            "input_scope": "ordered-date-close-calculation-input",
            "input_sha256": history_fingerprint(used, close_only=True),
            "input_start": used[0].date if used else None,
            "input_end": used[-1].date if used else None, "input_count": len(used),
            "input_fields": ["close"], "calculation": calculation, "parameters": parameters,
            "input_order": "provider order", "bars_retained": False,
        }
    except Exception:
        return {"status": "unavailable", "reason": "Input provenance capture failed", "bars_retained": False}
