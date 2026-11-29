"""Select a shipping method and estimate delivery in business days."""

from .models import DeliveryQuote, Order, ShippingBasis
from .orders import basket_weight_grams, shipping_basis
from .terms import EXPRESS, FREE_STANDARD, HEAVY_PARCEL_GRAMS, REMOTE_STANDARD, SHIPPING_TERMS, STANDARD


def shipping_method(basis: ShippingBasis) -> str:
    if basis.express:
        return EXPRESS
    if not basis.remote and basis.subtotal_cents > 10_000:
        return FREE_STANDARD
    return REMOTE_STANDARD if basis.remote else STANDARD


def estimate_business_days(order: Order, method: str) -> int:
    days = SHIPPING_TERMS[method].business_days
    if method == EXPRESS and order.zone == "remote":
        return days
    if basket_weight_grams(order) > HEAVY_PARCEL_GRAMS:
        days += 1
    return days


def quote_delivery(order: Order) -> DeliveryQuote:
    method = shipping_method(shipping_basis(order))
    return DeliveryQuote(method, estimate_business_days(order, method))
