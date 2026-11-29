"""Select a shipping method and estimate delivery in business days."""

from .models import DeliveryQuote, Order, ShippingBasis
from .orders import basket_weight_grams, shipping_basis
from .policy import delivery_method_for
from .terms import HEAVY_PARCEL_GRAMS, SHIPPING_TERMS


def shipping_method(basis: ShippingBasis) -> str:
    return delivery_method_for(basis)


def estimate_business_days(order: Order, method: str) -> int:
    days = SHIPPING_TERMS[method].business_days
    if basket_weight_grams(order) > HEAVY_PARCEL_GRAMS:
        days += 1
    return days


def quote_delivery(order: Order) -> DeliveryQuote:
    method = shipping_method(shipping_basis(order))
    return DeliveryQuote(method, estimate_business_days(order, method))
