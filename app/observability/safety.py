"""Allowlisted, bounded trace projections. Never collect model messages/prompts."""
from __future__ import annotations

import json
import math
import os
import re

ARGUMENTS = {"ticker", "period", "interval", "window", "limit", "growth_rate", "discount_rate", "terminal_growth", "years"}
RESULT_FIELDS = {"ticker", "source", "timestamp", "as_of", "data_period", "period", "period_end", "status", "metric", "value",
                 "price", "currency", "revenue", "net_income", "ebitda", "eps_diluted", "free_cash_flow", "total_debt",
                 "cash_and_equivalents", "inputs", "input_provenance", "period_status", "field_metadata"}
SENSITIVE = re.compile(r"key|token|authorization|cookie|password|secret|credential|environment|headers|^env$", re.I)
PRIVATE = {"messages", "prompt", "response", "reasoning", "thinking", "chain_of_thought", "analysis", "traceback"}


def error_category(error) -> str | None:
    if not error:
        return None
    text = str(error).lower()
    for marker, category in (("rate limit", "rate_limit"), ("ratelimit", "rate_limit"), ("429", "rate_limit"), ("run_timeout", "run_timeout"),
        ("llm_timeout", "llm_timeout"), ("tool_timeout", "tool_timeout"), ("timed out", "tool_timeout"),
        ("ticker mismatch", "wrong_ticker"), ("unknown tool", "unknown_tool"), ("validationerror", "invalid_arguments"),
        ("invalid_data", "invalid_data"), ("empty_data", "missing_data"), ("unsupported", "unsupported_market"),
        ("assembly", "report_assembly_error"), ("cancel", "cancelled")):
        if marker in text:
            return category
    return "execution_error"


class SafeProjection:
    def __init__(self, *, text_limit=240, payload_limit=8192):
        self.text_limit = text_limit
        self.payload_limit = payload_limit
        self.truncated = False
        # Values are used for defense in depth only, never returned or recorded.
        self._secrets = tuple(value for key, value in os.environ.items() if len(value) >= 4 and SENSITIVE.search(key))

    def text(self, value):
        value = str(value)
        for secret in self._secrets:
            value = value.replace(secret, "[redacted]")
        value = re.sub(r"https?://[^\s<>]+", "[URL withheld]", value, flags=re.I)
        value = re.sub(r"(?i)(bearer\s+|(?:api[_-]?key|token|password|secret|authorization|cookie)\s*[=:]\s*)[^\r\n,;]+", r"\1[redacted]", value)
        value = re.sub(r"\bsk-[\w-]+", "[redacted]", value)
        value = re.sub(r"(?<!\w)/(?:Users|home|private|tmp|var|etc|opt)/[^\s<>]+", "[path withheld]", value)
        if len(value) > self.text_limit:
            self.truncated = True
            value = value[:self.text_limit] + " [truncated]"
        return value

    def clean(self, value, depth=0):
        if depth > 6:
            self.truncated = True
            return "[truncated]"
        if isinstance(value, dict):
            result = {}
            for index, (key, item) in enumerate(value.items()):
                if index >= 48:
                    self.truncated = True
                    result["_truncated"] = True
                    break
                if SENSITIVE.search(str(key)) or any(word in str(key).lower() for word in PRIVATE):
                    continue
                result[self.text(key)] = self.clean(item, depth + 1)
            return result
        if isinstance(value, (list, tuple)):
            if len(value) > 40:
                self.truncated = True
            return [self.clean(item, depth + 1) for item in value[:40]]
        if isinstance(value, float):
            return value if math.isfinite(value) else None
        if isinstance(value, (int, bool)) or value is None:
            return value
        return self.text(value)

    def bounded(self, value):
        safe = self.clean(value)
        if len(json.dumps(safe, ensure_ascii=True)) > self.payload_limit:
            self.truncated = True
            return {"_truncated": True, "summary": "Payload exceeded trace limit; details withheld"}
        return safe

    def arguments(self, args):
        args = args or {}
        allowed = {key: value for key, value in args.items() if key in ARGUMENTS}
        if len(allowed) != len(args):
            allowed["_omitted_argument_fields"] = len(args) - len(allowed)
        return self.bounded(allowed)

    def result(self, raw):
        if raw is None:
            return None
        if len(raw) > 2_000_000:
            self.truncated = True
            return json.dumps({"_truncated": True, "summary": "Result exceeded inspection limit"})
        try:
            payload = json.loads(raw)
        except (ValueError, TypeError):
            return json.dumps({"summary": "Non-JSON result withheld; not verified evidence"})
        if not isinstance(payload, dict):
            return json.dumps({"summary": "Non-object result withheld"})
        result = {key: value for key, value in payload.items() if key in RESULT_FIELDS}
        if isinstance(result.get("inputs"), dict):
            # Financial calculation inputs are public structured values, but
            # unknown/nested text and credentials are still filtered below.
            result["inputs"] = self.clean(result["inputs"])
        if isinstance(payload.get("bars"), list):
            result["bar_count"] = len(payload["bars"])
        if isinstance(payload.get("items"), list):
            result["item_count"] = len(payload["items"])
        if payload.get("error"):
            result["error_category"] = error_category(payload["error"])
        return json.dumps(self.bounded(result), allow_nan=False)
