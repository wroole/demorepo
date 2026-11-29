import pytest

from parcel_shop import (
    ReturnRequest, build_invoice, checkout_total, create_order, quote_delivery, quote_return,
    render_invoice,
)
from parcel_shop.discounts import coupon_discount_cents
from parcel_shop.models import ReturnQuote


@pytest.mark.parametrize(
    ("items", "fee", "method", "label"),
    [
        pytest.param([("lamp", 1), ("mat", 3)], 500, "standard", "Standard delivery", id="below"),
        pytest.param(
            [("lamp", 1), ("mug", 1), ("mat", 1), ("notebook", 1)],
            0, "free-standard", "Free delivery", id="above",
        ),
    ],
)
def test_delivery_threshold_in_all_three_customer_views(items, fee, method, label):
    order = create_order("P-50", items)

    assert checkout_total(order).shipping_cents == fee
    assert quote_delivery(order).method == method
    assert build_invoice(order, 1).shipping_label == label


@pytest.mark.parametrize(("cents", "discount"), [(4_999, 0), (5_001, 500), (5_555, 556)])
def test_coupon_amounts(cents, discount):
    assert coupon_discount_cents(cents, "WELCOME10") == discount


def test_checkout_with_a_coupon_and_membership():
    order = create_order("P-51", [("lamp", 1), ("mug", 1)], coupon="WELCOME10", member=True)

    checkout_total(order)


@pytest.mark.parametrize(
    ("zones", "days"), [({}, 3), ({"zone": "remote"}, 5)], ids=["local", "remote"],
)
def test_delivery_time_for_a_light_parcel(zones, days):
    order = create_order("P-52", [("lamp", 2), ("mat", 1)], **zones)

    assert quote_delivery(order).business_days == days


@pytest.mark.parametrize("days", [5, 20])
def test_invoice_shows_the_return_window_on_delivered_orders(days):
    order = create_order("P-53", [("mug", 1)])

    assert build_invoice(order, days).return_window_open


def test_damaged_claim_without_a_photo_is_refused():
    order = create_order("P-54", [("mug", 1)])

    assert quote_return(order, ReturnRequest("mug", 1, 1, reason="damaged")) == ReturnQuote(
        False, "photo-required",
    )


def test_return_for_a_different_product_is_refused():
    order = create_order("P-55", [("mug", 1)])

    with pytest.raises(ValueError, match="not on this order"):
        quote_return(order, ReturnRequest("lamp", 1, 1))


def test_invoice_preview_is_available():
    order = create_order("P-57", [("lamp", 1)], zone="remote")

    assert render_invoice(build_invoice(order, 45)) is not None
