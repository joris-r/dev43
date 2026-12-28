# Orders: operations

Part:
- /common/technical/orders

Initial state:
- [empty] No order.

## Place order

Inputs:
- `id: string`
- `badge: string`
- `product: string`
- `quantity: /stock/model/quantity`
- `amount: /payments/model/amount`

Cases:
1. [held] When an order has `id`.
2. [placed] Otherwise:
   - Effect: a new order `<order>`, with `id`, `badge`, `product`, `quantity`
     and `amount`, its `payment` and its `stock` `waiting`.
   - Result: `order: /orders/model/order`, `<order>`.

## Show order

Inputs:
- `id: string`

Cases:
1. [unknown] When no order has `id`.
2. [shown] Otherwise:
   - Result: `status: one of pending, confirmed, cancelled`,
     `status(<order>)`, `<order>` being the order with `id`.

## Record paid

Inputs:
- `order: /orders/model/order`

Cases:
1. [known] When `order.payment` is not `waiting`.
2. [to-refund] When `order.stock` is `refused`:
   - Effect: `order.payment` is `refunded`.
3. [paid] Otherwise:
   - Effect: `order.payment` is `paid`.

## Record unpaid

Inputs:
- `order: /orders/model/order`

Cases:
1. [known] When `order.payment` is not `waiting`.
2. [to-release] When `order.stock` is `reserved`:
   - Effect: `order.payment` is `refused`, and `order.stock` is `released`.
3. [unpaid] Otherwise:
   - Effect: `order.payment` is `refused`.

## Record reserved

Inputs:
- `order: /orders/model/order`

Cases:
1. [known] When `order.stock` is not `waiting`.
2. [to-release] When `order.payment` is `refused`:
   - Effect: `order.stock` is `released`.
3. [reserved] Otherwise:
   - Effect: `order.stock` is `reserved`.

## Record short

Inputs:
- `order: /orders/model/order`

Cases:
1. [known] When `order.stock` is not `waiting`.
2. [to-refund] When `order.payment` is `paid`:
   - Effect: `order.stock` is `refused`, and `order.payment` is `refunded`.
3. [short] Otherwise:
   - Effect: `order.stock` is `refused`.
