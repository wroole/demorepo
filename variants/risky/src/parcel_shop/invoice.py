"""Build and render a receipt for the customer."""

from .checkout import checkout_total
from .models import Invoice, InvoiceLine, Order, OrderLine, ShippingBasis
from .money import format_euros
from .orders import line_subtotal_cents, shipping_basis
from .terms import EXPRESS, FREE_STANDARD, REMOTE_STANDARD, SHIPPING_TERMS, STANDARD

_FREE_LABEL = SHIPPING_TERMS[FREE_STANDARD].label


def shipping_label(basis: ShippingBasis) -> str:
    if basis.express:
        return SHIPPING_TERMS[EXPRESS].label
    if not basis.remote and basis.subtotal_cents > 10_000:
        return _FREE_LABEL
    method = REMOTE_STANDARD if basis.remote else STANDARD
    return SHIPPING_TERMS[method].label


def _invoice_window_open(days_since_delivery: int) -> bool:
    return not (days_since_delivery < 0 or days_since_delivery > 30)


def _invoice_line(line: OrderLine) -> InvoiceLine:
    return InvoiceLine(line.product.sku, line.product.name, line.quantity, line_subtotal_cents(line))


def build_invoice(order: Order, days_since_delivery: int) -> Invoice:
    return Invoice(
        order.number,
        tuple(_invoice_line(line) for line in order.lines),
        checkout_total(order),
        shipping_label(shipping_basis(order)),
        _invoice_window_open(days_since_delivery),
    )


def render_invoice(invoice: Invoice) -> str:
    rows = [f"Invoice {invoice.order_number}"]
    rows.extend(
        f"{line.quantity} x {line.description}: {format_euros(line.subtotal_cents)}"
        for line in invoice.lines
    )
    charges = invoice.charges
    rows.append(f"Merchandise discount: {format_euros(charges.discount_cents)}")
    rows.append(f"{invoice.shipping_label}: {format_euros(charges.shipping_cents)}")
    rows.append(f"Total: {format_euros(charges.total_cents)}")
    rows.append("Return window: open" if invoice.return_window_open else "Return window: closed")
    return "\n".join(rows)
