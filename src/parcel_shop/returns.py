"""Evaluate a merchandise return and its refund."""

from .discounts import discount_cents
from .models import Order, OrderLine, ReturnQuote, ReturnRequest
from .money import round_ratio
from .orders import basket_subtotal_cents, find_line, line_subtotal_cents
from .terms import DROP_OFF_CENTS, OPENED_RESTOCKING_PER_UNIT_CENTS, PICKUP_CENTS


def _return_window_open(days_since_delivery: int) -> bool:
    return not (days_since_delivery < 0 or days_since_delivery > 30)


def _mixed_basket_credit_cents(order: Order, line: OrderLine, quantity: int, subtotal: int) -> int:
    """Apportion the basket discount by line, leaving the balance on the last line."""
    discount = discount_cents(order, subtotal)
    remaining_discount = discount
    for index, basket_line in enumerate(order.lines):
        gross = line_subtotal_cents(basket_line)
        if remaining_discount == 0:
            share = 0
        elif index == len(order.lines) - 1:
            share = remaining_discount
        else:
            share = min(remaining_discount, round_ratio(gross * discount, subtotal))
        if basket_line == line:
            if quantity == line.quantity:
                return gross - share
            return (gross - share) * quantity // line.quantity
        remaining_discount -= share
    raise ValueError("Return line is missing from the basket")


def quote_return(order: Order, request: ReturnRequest) -> ReturnQuote:
    line = find_line(order, request.sku)
    if type(request.quantity) is not int or not 1 <= request.quantity <= line.quantity:
        raise ValueError("Return quantity must be between one and the number purchased")
    if not _return_window_open(request.days_since_delivery):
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
            fee += OPENED_RESTOCKING_PER_UNIT_CENTS * request.quantity
    else:
        raise ValueError("Unknown return reason")

    subtotal = basket_subtotal_cents(order)
    if len(order.lines) > 1:
        credit = _mixed_basket_credit_cents(order, line, request.quantity, subtotal)
    else:
        net_subtotal = subtotal - discount_cents(order, subtotal)
        gross = line.product.unit_price_cents * request.quantity
        credit = round_ratio(gross * net_subtotal, subtotal)
    fees = min(credit, fee)
    return ReturnQuote(True, "approved", credit, fees, credit - fees)
