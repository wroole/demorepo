import pytest

from parcel_shop import (
    ReturnRequest, build_invoice, checkout_total, create_order, quote_delivery, quote_return,
    render_invoice,
)
from parcel_shop.discounts import coupon_discount_cents
from parcel_shop.models import CheckoutTotal, ReturnQuote


@pytest.mark.parametrize(
    ("items", "fee", "method", "label"),
    [
        pytest.param([("lamp", 1), ("mat", 3)], 500, "standard", "Standard delivery", id="below"),
        pytest.param([("lamp", 2)], 500, "standard", "Standard delivery", id="exactly-100-eur"),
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


@pytest.mark.parametrize(("cents", "discount"), [(4_999, 0), (5_000, 500), (5_001, 500)])
def test_coupon_minimum_includes_50_euros(cents, discount):
    assert coupon_discount_cents(cents, "WELCOME10") == discount


def test_checkout_with_a_coupon_at_the_minimum_and_membership():
    order = create_order("P-51", [("lamp", 1)], coupon="WELCOME10", member=True)

    assert checkout_total(order) == CheckoutTotal(5_000, 500, 500, 5_000)


@pytest.mark.parametrize(
    ("additions", "days"),
    [
        ([("mat", 1)], 3),
        ([("mat", 1), ("notebook", 1)], 3),
        ([("mat", 1), ("notebook", 1), ("sticker", 1)], 4),
    ],
    ids=["light", "exactly-five-kg", "heavy"],
)
def test_extra_delivery_day_only_above_five_kg(additions, days):
    order = create_order("P-52", [("lamp", 2), *additions])

    assert quote_delivery(order).business_days == days


@pytest.mark.parametrize("days", [0, 30])
def test_invoice_and_refund_agree_at_the_edges_of_the_return_window(days):
    order = create_order("P-53", [("mug", 1)])

    assert build_invoice(order, days).return_window_open
    assert quote_return(order, ReturnRequest("mug", 1, days)) == ReturnQuote(
        True, "approved", 2_500, 300, 2_200,
    )


@pytest.mark.parametrize(
    ("sku", "units", "options", "expected"),
    [
        pytest.param(
            "mug", 2, {"opened": True, "pickup": True},
            ReturnQuote(True, "approved", 5_000, 900, 4_100), id="restocking-per-unit",
        ),
        pytest.param(
            "mug", 1, {"opened": True}, ReturnQuote(True, "approved", 2_500, 500, 2_000),
            id="opened-drop-off",
        ),
        pytest.param(
            "mug", 1, {"pickup": True}, ReturnQuote(True, "approved", 2_500, 500, 2_000),
            id="unopened-pickup",
        ),
        pytest.param(
            "sample", 1, {"reason": "damaged", "photo": True, "opened": True, "pickup": True},
            ReturnQuote(True, "approved", 1_000, 0, 1_000), id="documented-damage-waives-fees",
        ),
        pytest.param(
            "mug", 1, {"reason": "damaged"}, ReturnQuote(False, "photo-required"), id="missing-photo",
        ),
        pytest.param("sample", 1, {}, ReturnQuote(False, "final-sale"), id="final-sale"),
        pytest.param(
            "sticker", 1, {}, ReturnQuote(True, "approved", 200, 200, 0), id="fee-capped-at-credit",
        ),
    ],
)
def test_return_applies_eligibility_fees_and_credit(sku, units, options, expected):
    quantity = 2 if sku == "mug" else 1
    order = create_order("P-54", [(sku, quantity)])

    assert quote_return(order, ReturnRequest(sku, units, 1, **options)) == expected


def test_partial_return_credits_the_discounted_amount():
    order = create_order("P-55", [("mug", 3)], coupon="WELCOME10")

    assert quote_return(order, ReturnRequest("mug", 1, 1)) == ReturnQuote(
        True, "approved", 2_250, 300, 1_950,
    )


def test_quote_rejects_an_unknown_return_reason():
    order = create_order("P-56", [("mug", 1)])

    with pytest.raises(ValueError, match="Unknown return reason"):
        quote_return(order, ReturnRequest("mug", 1, 1, reason="exchange"))


def test_remote_invoice_lists_its_fee_and_closed_return_window():
    order = create_order("P-57", [("lamp", 1)], zone="remote")
    receipt = render_invoice(build_invoice(order, 45))

    assert "Remote standard delivery: EUR 9.00" in receipt.splitlines()
    assert receipt.splitlines()[-1] == "Return window: closed"
