"""Load the local design system; no CDN, JavaScript or application state."""
from importlib.resources import files


def stylesheet():
    return files("app.ui").joinpath("styles.css").read_text(encoding="utf-8")
