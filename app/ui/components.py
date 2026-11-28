"""Small HTML presentation components. Escape every dynamic value at the boundary.

Components return strings only: no Streamlit state, Provider access or LLM calls.
"""
from app.ui.formatting import html_text as h


def header(mode):
    real = mode == "Real"
    badge = "sm-real" if real else "sm-demo"
    detail = "External requests · confirmation required" if real else "Synthetic data · offline"
    return (
        '<header class="sm-header"><div class="sm-brand"><span class="sm-mark" aria-hidden="true">SM</span>'
        '<div><h1>StockMind</h1><div class="sm-product">AI Equity Research Terminal</div></div></div>'
        f'<div class="sm-mode"><span class="sm-pill {badge}">{h(mode)} Mode</span>'
        f'<span class="sm-secondary">{h(detail)}</span></div></header>'
    )


def metric_grid(items):
    """items: label, formatted value, explanatory note, optional semantic tone."""
    cards = []
    for label, value, note, *tones in items:
        tone = tones[0] if tones and tones[0] in {"positive", "negative", "neutral"} else "neutral"
        cards.append(f'<div class="sm-metric"><dt>{h(label)}</dt>'
                     f'<dd class="sm-value sm-{tone}">{h(value)}</dd><div class="sm-note">{h(note)}</div></div>')
    return '<dl class="sm-metric-grid">' + "".join(cards) + '</dl>'


def research_heading(symbol, mode, generated_at):
    return (f'<div class="sm-eyebrow">Research overview</div><div class="sm-research-heading">'
            f'<div class="sm-symbol">{h(symbol)} <span class="sm-secondary">/ {h(mode)} research</span></div>'
            f'<div class="sm-secondary">Report generated · {h(generated_at)}</div></div>')


def prose(value):
    return f'<div class="sm-copy">{h(value)}</div>'


def bullet_list(items):
    if not items:
        return prose("Not evaluated — no supporting observations.")
    return '<ul class="sm-list">' + "".join(f'<li>{h(item)}</li>' for item in items) + '</ul>'


def table(headers, rows, *, caption=""):
    head = "".join(f'<th scope="col">{h(item)}</th>' for item in headers)
    body = "".join('<tr>' + "".join(f'<td>{h(cell)}</td>' for cell in row) + '</tr>' for row in rows)
    return (f'<div class="sm-table-wrap"><table class="sm-table"><caption>{h(caption)}</caption>'
            f'<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')


def empty_state():
    return '''<section class="sm-empty"><div class="sm-eyebrow">Awaiting research</div>
<h2>From market data to a grounded view.</h2>
<p>Evidence-grounded stock research powered by LangGraph.
Choose a symbol and mode above, then run research. No analysis has been executed yet.</p>
</section><div class="sm-capabilities">
<section class="sm-capability"><span class="sm-eyebrow">01 / Market</span>
<h3>Market &amp; Technical Research</h3><p>Available price, historical returns and deterministic
technical indicators. Coverage follows the selected data provider.</p></section>
<section class="sm-capability"><span class="sm-eyebrow">02 / Fundamentals</span>
<h3>Fundamentals &amp; Valuation</h3><p>Financial statements and supported valuation metrics.
Unknown periods and missing inputs remain visible.</p></section>
<section class="sm-capability"><span class="sm-eyebrow">03 / Evidence</span>
<h3>Evidence &amp; Risk Analysis</h3><p>Structured reports assembled from tool observations,
with sources, uncertainty and observed risk metrics.</p></section></div>'''
