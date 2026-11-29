"""Evaluate a merchandise return and its refund."""

from .discounts import discount_cents
from .models import Order, ReturnQuote, ReturnRequest
from .money import round_ratio
from .orders import basket_subtotal_cents, find_line
from .terms import DROP_OFF_CENTS, OPENED_RESTOCKING_PER_UNIT_CENTS, PICKUP_CENTS


def quote_return(order: Order, request: ReturnRequest) -> ReturnQuote:
    line = find_line(order, request.sku)
    if type(request.quantity) is not int or not 1 <= request.quantity <= line.quantity:
        raise ValueError("Return quantity must be between one and the number purchased")
    if request.days_since_delivery < 0 or request.days_since_delivery > 30:
        return ReturnQuote(False, "outside-window")
    if request.reason == "damaged":
        if not request.photo:
            return ReturnQuote(False, "photo-required")
        fee = 0
    elif request.reason == "changed_mind":
        if line.product.final_sale:
            return ReturnQuote(False, "final-sale")
        if request.pickup:
            fee = PICKUP_CENTS
        else:
            fee = DROP_OFF_CENTS
        if request.opened:
            fee += OPENED_RESTOCKING_PER_UNIT_CENTS
    else:
        raise ValueError("Unknown return reason")

    subtotal = basket_subtotal_cents(order)
    net_subtotal = subtotal - discount_cents(order, subtotal)
    gross = line.product.unit_price_cents * request.quantity
    credit = round_ratio(gross * net_subtotal, subtotal)
    fees = min(credit, fee)
    return ReturnQuote(True, "approved", credit, fees, credit - fees)
