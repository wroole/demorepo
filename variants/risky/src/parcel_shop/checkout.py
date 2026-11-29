"""Price an order, including delivery and the best discount."""

from .discounts import discount_cents
from .models import CheckoutTotal, Order, ShippingBasis
from .orders import shipping_basis
from .terms import EXPRESS, FREE_STANDARD, REMOTE_STANDARD, SHIPPING_TERMS, STANDARD

_FREE_FEE_CENTS = SHIPPING_TERMS[FREE_STANDARD].fee_cents


def shipping_fee_cents(basis: ShippingBasis) -> int:
    if basis.express:
        return SHIPPING_TERMS[EXPRESS].fee_cents
    if not basis.remote and basis.subtotal_cents > 10_000:
        return _FREE_FEE_CENTS
    method = REMOTE_STANDARD if basis.remote else STANDARD
    return SHIPPING_TERMS[method].fee_cents


def checkout_total(order: Order) -> CheckoutTotal:
    basis = shipping_basis(order)
    subtotal = basis.subtotal_cents
    discount = discount_cents(order, subtotal)
    shipping = shipping_fee_cents(basis)
    return CheckoutTotal(subtotal, discount, shipping, subtotal - discount + shipping)
