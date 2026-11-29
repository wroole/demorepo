import pytest

from parcel_shop import build_invoice, create_order, render_invoice


def test_invoice_lists_the_purchased_items_and_charges():
    order = create_order("P-30", [("mug", 2), ("mat", 1)], coupon=" welcome10 ")

    invoice = build_invoice(order, days_since_delivery=8)

    assert [line.sku for line in invoice.lines] == ["mug", "mat"]
    assert render_invoice(invoice).splitlines() == [
        "Invoice P-30",
        "2 x Stoneware mug: EUR 50.00",
        "1 x Desk mat: EUR 15.00",
        "Merchandise discount: EUR 6.50",
        "Standard delivery: EUR 5.00",
        "Total: EUR 63.50",
        "Return window: open",
    ]


@pytest.mark.parametrize(("days", "is_open"), [(-1, False), (1, True), (29, True), (31, False)])
def test_invoice_reports_when_the_return_window_is_open(days, is_open):
    order = create_order("P-31", [("mug", 1)])

    assert build_invoice(order, days).return_window_open is is_open
