"""Validate baskets and supply amounts used by checkout, delivery, and returns."""

from collections.abc import Iterable

from .catalog import get_product
from .models import Order, OrderLine, Service, ShippingBasis, Zone


def create_order(
    number: str,
    items: Iterable[tuple[str, int]],
    *,
    zone: Zone = "local",
    service: Service = "standard",
    member: bool = False,
    coupon: str | None = None,
) -> Order:
    number = number.strip()
    if not number:
        raise ValueError("An order number is required")
    if zone not in ("local", "remote") or service not in ("standard", "express"):
        raise ValueError("Unknown delivery zone or service")

    lines = {}
    for sku, quantity in items:
        if type(quantity) is not int or quantity < 1:
            raise ValueError("Quantities must be positive integers")
        product = get_product(sku)
        previous = lines.get(product.sku)
        if previous is not None:
            quantity += previous.quantity
        lines[product.sku] = OrderLine(product, quantity)
    if not lines:
        raise ValueError("The basket is empty")
    return Order(number, tuple(lines.values()), zone, service, member, coupon)


def line_subtotal_cents(line: OrderLine) -> int:
    return line.product.unit_price_cents * line.quantity


def basket_subtotal_cents(order: Order) -> int:
    return sum(line_subtotal_cents(line) for line in order.lines)


def basket_weight_grams(order: Order) -> int:
    return sum(line.product.unit_weight_grams * line.quantity for line in order.lines)


def shipping_basis(order: Order) -> ShippingBasis:
    return ShippingBasis(basket_subtotal_cents(order), order.zone == "remote", order.service == "express")


def find_line(order: Order, sku: str) -> OrderLine:
    product = get_product(sku)
    for line in order.lines:
        if line.product == product:
            return line
    raise ValueError(f"Product {product.sku!r} is not on this order")
