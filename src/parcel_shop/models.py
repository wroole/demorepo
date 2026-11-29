"""Immutable inputs and results shared by the shop's flows."""

from dataclasses import dataclass
from typing import Literal

Zone = Literal["local", "remote"]
Service = Literal["standard", "express"]
ReturnReason = Literal["changed_mind", "damaged"]


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    unit_price_cents: int
    unit_weight_grams: int
    final_sale: bool = False


@dataclass(frozen=True)
class OrderLine:
    product: Product
    quantity: int


@dataclass(frozen=True)
class Order:
    number: str
    lines: tuple[OrderLine, ...]
    zone: Zone
    service: Service
    member: bool
    coupon: str | None


@dataclass(frozen=True)
class ShippingBasis:
    subtotal_cents: int
    remote: bool
    express: bool


@dataclass(frozen=True)
class CheckoutTotal:
    subtotal_cents: int
    discount_cents: int
    shipping_cents: int
    total_cents: int


@dataclass(frozen=True)
class DeliveryQuote:
    method: str
    business_days: int


@dataclass(frozen=True)
class InvoiceLine:
    sku: str
    description: str
    quantity: int
    subtotal_cents: int


@dataclass(frozen=True)
class Invoice:
    order_number: str
    lines: tuple[InvoiceLine, ...]
    charges: CheckoutTotal
    shipping_label: str
    return_window_open: bool


@dataclass(frozen=True)
class ReturnRequest:
    sku: str
    quantity: int
    days_since_delivery: int
    reason: ReturnReason = "changed_mind"
    opened: bool = False
    photo: bool = False
    pickup: bool = False


@dataclass(frozen=True)
class ReturnQuote:
    approved: bool
    reason: str
    goods_cents: int = 0
    fees_cents: int = 0
    refund_cents: int = 0
