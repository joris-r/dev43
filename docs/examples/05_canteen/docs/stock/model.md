# Stock: model

## Stock

Part:
- /common/technical/stock

State:
- `products: set of /stock/model/product`
- `reservations: set of /stock/model/reservation`

Invariants:
- [one-product] No two products have the same `name`.
- [one-reservation] No two reservations have the same `order`.

## Product

Entity:
- `name: string`
- `available: integer`, how many no order holds.

Invariants:
- [positive] `available` is not below 0.

## Reservation

What was asked for an order, and what became of it.

Entity:
- `order: string`, the id of the order.
- `product: string`, the name of the product.
- `quantity: /stock/model/quantity`
- `status: one of reserved, refused, released`

## Quantity

Subset of:
- `integer`

Invariants:
- [range] From 1 to 100.
