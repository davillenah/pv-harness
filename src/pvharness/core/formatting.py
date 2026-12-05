"""Presentation helpers shared by module presenters. Numbers follow the language of the run."""
from pvharness.core import language

MISSING = "–"


def _localized(text):
    return text.replace(".", ",") if language.decimal_comma() else text


def latex(text):
    """A localized number safe inside a formula."""
    return text.replace(",", "{,}") if language.decimal_comma() else text


def join_and(items):
    """``a y b`` / ``a and b``."""
    return f" {language.word('and_')} ".join(items)


def number(value, decimals=2):
    """Fixed decimals with decimal comma; a missing value becomes a dash."""
    if value is None:
        return MISSING
    return _localized(f"{value:.{decimals}f}")


def grouped(value, decimals=0):
    """Decimal comma and, from one thousand, a point as thousands separator."""
    if abs(value) < 1000:
        return number(value, decimals)
    text = f"{value:,.{decimals}f}"
    return text.translate(str.maketrans(",.", ".,")) if language.decimal_comma() else text


def compact(value):
    """Number as typed, without trailing zeros, with decimal comma."""
    return _localized(f"{value:g}")


def bold(text):
    return "**" + text + "**"


def cells(values):
    """Markdown table cells without the outer pipes."""
    return " | ".join(values)


def table_row(*values):
    """Complete Markdown table row."""
    return "| " + " | ".join(str(v) for v in values) + " |"
