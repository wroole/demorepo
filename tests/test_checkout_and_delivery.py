import pytest

from parcel_shop import build_invoice, checkout_total, create_order, quote_delivery
from parcel_shop.models import CheckoutTotal, DeliveryQuote


@pytest.mark.parametrize(
    ("items", "options", "charges", "delivery", "label"),
    [
        pytest.param(
            [("mug", 1)], {}, (2_500, 0, 500, 3_000), ("standard", 3),
            "Standard delivery", id="local-standard",
        ),
        pytest.param(
            [("lamp", 2), ("mug", 1)], {}, (12_500, 0, 0, 12_500),
            ("free-standard", 3), "Free delivery", id="local-free",
        ),
        pytest.param(
            [("lamp", 2), ("mug", 1)], {"zone": "remote"}, (12_500, 0, 900, 13_400),
            ("remote-standard", 5), "Remote standard delivery", id="remote-standard",
        ),
        pytest.param(
            [("lamp", 2), ("mug", 1)], {"service": "express"}, (12_500, 0, 1_500, 14_000),
            ("express", 1), "Express delivery", id="local-express",
        ),
        pytest.param(
            [("mug", 1)], {"zone": "remote", "service": "express"}, (2_500, 0, 1_500, 4_000),
            ("express", 1), "Express delivery", id="remote-express",
        ),
        pytest.param(
            [("notebook", 1)], {"member": True}, (1_055, 53, 500, 1_502),
            ("standard", 3), "Standard delivery", id="rounded-member-discount",
        ),
        pytest.param(
            [("lamp", 2), ("notebook", 1)], {"coupon": "welcome10", "member": True},
            (11_055, 1_106, 0, 9_949), ("free-standard", 3), "Free delivery",
            id="threshold-uses-subtotal-before-discount",
        ),
    ],
)
def test_checkout_delivery_and_invoice_agree(items, options, charges, delivery, label):
    order = create_order("P-20", items, **options)

    assert checkout_total(order) == CheckoutTotal(*charges)
    assert quote_delivery(order) == DeliveryQuote(*delivery)
    invoice = build_invoice(order, days_since_delivery=1)
    assert invoice.charges == CheckoutTotal(*charges)
    assert invoice.shipping_label == label


@pytest.mark.parametrize("code", ["  ", "SAVE999"])
def test_checkout_rejects_an_unknown_coupon(code):
    order = create_order("P-21", [("mug", 3)], coupon=code)

    with pytest.raises(ValueError, match="Unknown discount code"):
        checkout_total(order)


def test_member_discount_still_applies_when_the_coupon_minimum_is_not_met():
    order = create_order("P-22", [("mug", 1)], coupon="WELCOME10", member=True)

    assert checkout_total(order) == CheckoutTotal(2_500, 125, 500, 2_875)
