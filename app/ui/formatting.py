"""Pure presentation helpers. Never calculate research metrics or infer units."""
from datetime import date, datetime, timezone
from html import escape
import math

NA = "N/A"


def finite_number(value):
    try:
        return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
    except OverflowError:
        return False


def number(value, digits=2):
    return f"{value:,.{digits}f}" if finite_number(value) else NA


def money(value, currency=None):
    text = number(value)
    if text == NA:
        return text
    return f"{text} {currency}" if currency else text


def percentage(value, *, signed=False):
    if not finite_number(value) or not math.isfinite(value * 100):
        return NA
    prefix = "+" if signed and value > 0 else ""
    return f"{prefix}{value * 100:.2f}%"


def multiple(value):
    return f"{number(value)}x" if finite_number(value) else NA


def compact_number(value):
    if not finite_number(value):
        return NA
    for scale, suffix in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(value) >= scale:
            return f"{value / scale:,.2f}{suffix}"
    return number(value)


def timestamp(value):
    """Use explicit UTC for instants; never invent a timezone or a quote date."""
    if not isinstance(value, str) or not value.strip():
        return NA
    try:
        if len(value) == 10:
            return date.fromisoformat(value).strftime("%d %b %Y")
        parsed = datetime.fromisoformat(value)
        if parsed.tzinfo is None:
            return parsed.strftime("%d %b %Y · %H:%M:%S") + " (timezone unknown)"
        return parsed.astimezone(timezone.utc).strftime("%d %b %Y · %H:%M:%S UTC")
    except (ValueError, OverflowError):
        return NA


def text(value, default=NA):
    return default if value is None or value == "" else str(value)


def html_text(value):
    """The single boundary for all dynamic content inside custom HTML."""
    return escape(text(value), quote=True)


def return_tone(value):
    """Color only observed return direction; this is not a trading signal."""
    if not finite_number(value) or value == 0:
        return "neutral"
    return "positive" if value > 0 else "negative"
