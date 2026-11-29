"""Calculate the best available merchandise discount."""

from .models import Order
from .money import percent_of
from .terms import MEMBER_PERCENT, WELCOME_COUPON, WELCOME_MIN_CENTS, WELCOME_PERCENT


def coupon_discount_cents(subtotal_cents: int, coupon: str | None) -> int:
    if coupon is None:
        return 0
    if coupon.strip().upper() != WELCOME_COUPON:
        raise ValueError("Unknown discount code")
    if subtotal_cents <= WELCOME_MIN_CENTS:
        return 0
    return percent_of(subtotal_cents, WELCOME_PERCENT)


def discount_cents(order: Order, subtotal_cents: int) -> int:
    member = percent_of(subtotal_cents, MEMBER_PERCENT) if order.member else 0
    return max(member, coupon_discount_cents(subtotal_cents, order.coupon))
