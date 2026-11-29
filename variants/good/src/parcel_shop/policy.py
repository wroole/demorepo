"""Policy decisions shared across checkout, delivery, invoicing, and returns."""

from .models import ShippingBasis
from .terms import EXPRESS, FREE_STANDARD, REMOTE_STANDARD, STANDARD

FREE_STANDARD_OVER_CENTS = 10_000
RETURN_WINDOW_DAYS = 30


def delivery_method_for(basis: ShippingBasis) -> str:
    if basis.express:
        return EXPRESS
    if basis.remote:
        return REMOTE_STANDARD
    if basis.subtotal_cents > FREE_STANDARD_OVER_CENTS:
        return FREE_STANDARD
    return STANDARD


def return_window_open(days_since_delivery: int) -> bool:
    return 0 <= days_since_delivery <= RETURN_WINDOW_DAYS
