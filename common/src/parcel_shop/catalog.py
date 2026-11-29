"""The fixed product catalog."""

from .models import Product

_PRODUCTS = {
    "mug": Product("mug", "Stoneware mug", 2_500, 300),
    "lamp": Product("lamp", "Desk lamp", 5_000, 2_000),
    "mat": Product("mat", "Desk mat", 1_500, 800),
    "notebook": Product("notebook", "Pocket notebook", 1_055, 200),
    "sample": Product("sample", "Sample pack", 1_000, 100, final_sale=True),
    "sticker": Product("sticker", "Vinyl sticker", 200, 10),
}


def get_product(sku: str) -> Product:
    try:
        return _PRODUCTS[sku.strip().lower()]
    except KeyError:
        raise ValueError(f"Unknown product: {sku!r}") from None
