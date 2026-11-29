import pytest

from parcel_shop import ReturnRequest, create_order, quote_return
from parcel_shop.models import ReturnQuote


@pytest.mark.parametrize("quantity", [0, 3, True])
def test_return_quantity_cannot_exceed_the_purchased_line_or_be_invalid(quantity):
    order = create_order("P-40", [("mug", 2)])

    with pytest.raises(ValueError, match="Return quantity"):
        quote_return(order, ReturnRequest("mug", quantity, 1))


@pytest.mark.parametrize("days", [-1, 31])
def test_shop_refuses_returns_outside_the_window(days):
    order = create_order("P-41", [("mug", 1)])

    assert quote_return(order, ReturnRequest("mug", 1, days)) == ReturnQuote(False, "outside-window")
