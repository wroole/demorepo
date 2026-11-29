import pytest

from parcel_shop import create_order
from parcel_shop.orders import basket_subtotal_cents, basket_weight_grams, find_line


def test_order_keeps_first_position_when_merging_normalized_skus():
    order = create_order(" P-10 ", [(" MUG ", 1), ("lamp", 1), ("mug", 2)])

    assert order.number == "P-10"
    assert [(line.product.sku, line.quantity) for line in order.lines] == [("mug", 3), ("lamp", 1)]


@pytest.mark.parametrize(
    ("items", "cents", "grams"),
    [
        ([("mug", 2)], 5_000, 600),
        ([("mat", 3), ("notebook", 1)], 5_555, 2_600),
        ([("lamp", 3)], 15_000, 6_000),
        ([("sample", 2), ("sticker", 1)], 2_200, 210),
    ],
)
def test_basket_subtotals_and_weights(items, cents, grams):
    order = create_order("P-11", items)

    assert basket_subtotal_cents(order) == cents
    assert basket_weight_grams(order) == grams


@pytest.mark.parametrize(
    ("number", "items", "options", "message"),
    [
        (" ", [("mug", 1)], {}, "order number"),
        ("P-12", [("mug", 1)], {"zone": "overseas"}, "Unknown delivery"),
        ("P-12", [("mug", 1)], {"service": "drone"}, "Unknown delivery"),
        ("P-12", [], {}, "basket is empty"),
        ("P-12", [("mug", 0)], {}, "positive integers"),
        ("P-12", [("mug", -1)], {}, "positive integers"),
        ("P-12", [("mug", True)], {}, "positive integers"),
        ("P-12", [("mystery", 1)], {}, "Unknown product"),
    ],
)
def test_invalid_orders_are_rejected(number, items, options, message):
    with pytest.raises(ValueError, match=message):
        create_order(number, items, **options)


def test_find_line_accepts_customer_sku_spelling():
    order = create_order("P-13", [("mug", 2), ("lamp", 1)])

    assert find_line(order, " MuG ").quantity == 2


def test_find_line_distinguishes_an_item_not_purchased():
    order = create_order("P-14", [("mug", 1)])

    with pytest.raises(ValueError, match="not on this order"):
        find_line(order, "lamp")
