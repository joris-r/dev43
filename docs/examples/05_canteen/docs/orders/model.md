# Orders: model

## Orders

Part:
- /common/technical/orders

State:
- `orders: set of /orders/model/order`

Invariants:
- [one-id] No two orders have the same `id`.

## Order

What a member of the staff buys at a till.

Entity:
- `id: string`, chosen by the till.
- `badge: string`, the number of the buyer's badge.
- `product: string`, the name of the product.
- `quantity: /stock/model/quantity`
- `amount: /payments/model/amount`, for the whole order.
- `payment: one of waiting, paid, refused, refunded`, what is known of it.
- `stock: one of waiting, reserved, refused, released`, what is known of it.

Invariants:
- [paid-for-nothing] `payment` is not `paid` when `stock` is `refused`.
- [held-for-nothing] `stock` is not `reserved` when `payment` is `refused`.

Definitions:
- [status] `status(order: /orders/model/order): one of pending, confirmed, cancelled`:
  1. `confirmed` when `order.payment` is `paid` and `order.stock` is
     `reserved`;
  2. `cancelled` when `order.payment` or `order.stock` is `refused`;
  3. otherwise, `pending`.
