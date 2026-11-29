"""Integer-cents arithmetic; shop amounts are nonnegative."""

_CENTS_PER_EURO = 100


def round_ratio(numerator: int, denominator: int) -> int:
    """Round a nonnegative ratio to the nearest integer, with halves up."""
    whole, remainder = divmod(numerator, denominator)
    return whole + (2 * remainder >= denominator)


def percent_of(cents: int, percent: int) -> int:
    return round_ratio(cents * percent, 100)


def format_euros(cents: int) -> str:
    euros, remainder = divmod(cents, _CENTS_PER_EURO)
    return f"EUR {euros}.{remainder:02d}"
