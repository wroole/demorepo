"""Evaluate a merchandise return and its refund."""

from .discounts import discount_cents
from .models import Order, OrderLine, ReturnQuote, ReturnRequest
from .money import round_ratio
from .orders import basket_subtotal_cents, find_line
from .policy import return_window_open
from .terms import DROP_OFF_CENTS, OPENED_RESTOCKING_PER_UNIT_CENTS, PICKUP_CENTS


def _denial_reason(line: OrderLine, request: ReturnRequest) -> str | None:
    if not return_window_open(request.days_since_delivery):
        return "outside-window"
    if request.reason == "damaged":
        return None if request.photo else "photo-required"
    if request.reason != "changed_mind":
        raise ValueError("Unknown return reason")
    return "final-sale" if line.product.final_sale else None


def _return_fees_cents(request: ReturnRequest) -> int:
    if request.reason == "damaged":
        return 0
    label = PICKUP_CENTS if request.pickup else DROP_OFF_CENTS
    restocking = OPENED_RESTOCKING_PER_UNIT_CENTS * request.quantity if request.opened else 0
    return label + restocking


def _goods_credit_cents(order: Order, line: OrderLine, quantity: int) -> int:
    subtotal = basket_subtotal_cents(order)
    net_subtotal = subtotal - discount_cents(order, subtotal)
    gross = line.product.unit_price_cents * quantity
    return round_ratio(gross * net_subtotal, subtotal)


def quote_return(order: Order, request: ReturnRequest) -> ReturnQuote:
    line = find_line(order, request.sku)
    if type(request.quantity) is not int or not 1 <= request.quantity <= line.quantity:
        raise ValueError("Return quantity must be between one and the number purchased")
    denial = _denial_reason(line, request)
    if denial is not None:
        return ReturnQuote(False, denial)
    credit = _goods_credit_cents(order, line, request.quantity)
    fees = min(credit, _return_fees_cents(request))
    return ReturnQuote(True, "approved", credit, fees, credit - fees)
