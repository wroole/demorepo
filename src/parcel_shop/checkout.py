"""Price an order, including delivery and the best discount."""

from .discounts import discount_cents
from .models import CheckoutTotal, Order, ShippingBasis
from .orders import shipping_basis
from .policy import delivery_method_for
from .terms import SHIPPING_TERMS


def shipping_fee_cents(basis: ShippingBasis) -> int:
    return SHIPPING_TERMS[delivery_method_for(basis)].fee_cents


def checkout_total(order: Order) -> CheckoutTotal:
    basis = shipping_basis(order)
    subtotal = basis.subtotal_cents
    discount = discount_cents(order, subtotal)
    shipping = shipping_fee_cents(basis)
    return CheckoutTotal(subtotal, discount, shipping, subtotal - discount + shipping)
