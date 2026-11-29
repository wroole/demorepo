"""Shared names and prices used by the customer-facing screens."""

from dataclasses import dataclass

STANDARD = "standard"
FREE_STANDARD = "free-standard"
REMOTE_STANDARD = "remote-standard"
EXPRESS = "express"


@dataclass(frozen=True)
class ShippingTerms:
    fee_cents: int
    label: str
    business_days: int


SHIPPING_TERMS = {
    STANDARD: ShippingTerms(500, "Standard delivery", 3),
    FREE_STANDARD: ShippingTerms(0, "Free delivery", 3),
    REMOTE_STANDARD: ShippingTerms(900, "Remote standard delivery", 5),
    EXPRESS: ShippingTerms(1_500, "Express delivery", 1),
}

HEAVY_PARCEL_GRAMS = 5_000
MEMBER_PERCENT = 5
WELCOME_COUPON = "WELCOME10"
WELCOME_MIN_CENTS = 5_000
WELCOME_PERCENT = 10
DROP_OFF_CENTS = 300
PICKUP_CENTS = 500
OPENED_RESTOCKING_PER_UNIT_CENTS = 200
