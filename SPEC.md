# Parcel Shop specification

Both demo versions expose the same public API in `parcel_shop`: `create_order`,
`checkout_total`, `quote_delivery`, `build_invoice`, `render_invoice`,
`ReturnRequest`, and `quote_return`. The following rules describe the intended
behavior of both versions. All money is in integer euro cents.

| SKU | Price | Weight | Final sale |
| --- | ---: | ---: | --- |
| `mug` | €25.00 | 300 g | No |
| `lamp` | €50.00 | 2,000 g | No |
| `mat` | €15.00 | 800 g | No |
| `notebook` | €10.55 | 200 g | No |
| `sample` | €10.00 | 100 g | Yes |
| `sticker` | €2.00 | 10 g | No |

1. **Orders.** An order needs a nonblank number, a nonempty basket, known SKUs,
   and positive whole-number quantities. SKUs are case-insensitive and ignore
   surrounding spaces. Repeat lines merge in the order of their first occurrence.
2. **Checkout.** Members get 5% off merchandise. `WELCOME10` gives 10% off a
   merchandise subtotal of **at least €50**. Trim surrounding spaces and ignore
   the coupon's case; reject unknown codes. Apply the bigger discount and round
   to the nearest cent, halves up. Shipping is added after the discount.
3. **Delivery.** Local standard is €5 and takes three business days. It is free
   **above €100** in merchandise before discounts; exactly €100 still pays €5.
   Remote standard is €9 and takes five business days. Express is €15 and takes
   one business day in either zone. Add one business day above 5 kg, regardless
   of method. Checkout, delivery, and invoice must agree about the chosen method.
4. **Invoice.** Show line quantities and amounts, discount, delivery label and
   fee, total, and whether the return window is open on the supplied day. The
   window is day **0 through 30 inclusive**, with delivery day counted as day 0.
5. **Returns.** A request must identify a purchased SKU and a positive integer
   quantity no larger than the purchased quantity. Outside the window, refuse
   the request. Within it, damaged claims require a photo and have no fees, even
   for final-sale goods. Change-of-mind returns exclude final-sale goods and pay
   €3 for drop-off or €5 for pickup, plus €2 **per returned unit** if opened.
   Credit the returned merchandise at the proportion of the paid, discounted
   subtotal attributable to the requested units, rounded to cents (halves up).
   Cap fees at the credit. The original delivery charge is never refunded.
