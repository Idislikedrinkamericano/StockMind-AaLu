"""Local Plotly layout shared with the P4-B1 research terminal."""
from html import escape

BACKGROUND = "#131C2B"
TEXT = "#F1F5F9"
SECONDARY = "#94A3B8"
BORDER = "#263244"
ACCENT = "#38D6B4"
POSITIVE = "#2DD4A4"
NEGATIVE = "#F87171"
WARNING = "#F0B65A"
INFORMATION = "#60A5FA"

# Selection/zoom stay client-side; no event callback or external chart service.
PLOT_CONFIG = {"displaylogo": False, "responsive": True, "scrollZoom": False}


def apply_theme(fig, history, title: str, *, height: int = 320, display_range: str = "All Available"):
    mode = "Demo research · Synthetic data · Not live market data" if history.mode == "Demo" else "Real research · observed history, not a live quote"
    fig.update_layout(
        template="plotly_dark", paper_bgcolor=BACKGROUND, plot_bgcolor=BACKGROUND,
        font=dict(family="Arial, sans-serif", size=12, color=TEXT),
        title=dict(text=escape(f"{history.symbol} · {title}"), font=dict(size=16)),
        height=height, autosize=True, margin=dict(l=55, r=20, t=65, b=50),
        hovermode="x unified", hoverlabel=dict(bgcolor=BACKGROUND, font_color=TEXT),
        legend=dict(orientation="h", y=1.02, x=0, yanchor="bottom", font=dict(color=SECONDARY)),
        # Numeric values/identifiers only come from the sanitized, bounded DTO.
        meta={**history.provenance(), "data_label": mode, "display_range": display_range},
        # Preserve zoom on an ordinary rerun; reset it when the selected data
        # window changes, so a prior zoom cannot hide the newly selected bars.
        uirevision=f"{history.run_id}:{display_range}",
    )
    fig.update_xaxes(gridcolor=BORDER, zeroline=False, linecolor=BORDER,
                     tickfont=dict(color=SECONDARY), title_font=dict(color=SECONDARY), type="date")
    fig.update_yaxes(gridcolor=BORDER, zerolinecolor=BORDER, linecolor=BORDER,
                     tickfont=dict(color=SECONDARY), title_font=dict(color=SECONDARY))
    return fig
