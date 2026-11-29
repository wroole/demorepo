import pytest

from parcel_shop.money import format_euros, round_ratio


@pytest.mark.parametrize(
    ("numerator", "denominator", "cents"),
    [(0, 3, 0), (1, 3, 0), (2, 3, 1), (5, 2, 3), (999, 100, 10)],
)
def test_ratios_round_to_the_nearest_cent_with_halves_up(numerator, denominator, cents):
    assert round_ratio(numerator, denominator) == cents


@pytest.mark.parametrize(
    ("cents", "display"), [(0, "EUR 0.00"), (5, "EUR 0.05"), (1_055, "EUR 10.55")],
)
def test_invoice_amounts_have_two_decimal_places(cents, display):
    assert format_euros(cents) == display
