# Orders: outbound

Part:
- /common/technical/orders

Default failure:
- [failed] Any other answer, or none within 5 s: sent again every minute,
  until one comes.

Default delivery:
- [!stop] A send not finished when the service stops is sent again at the
  next start.

## Charge

After:
- /orders/operations/place-order/placed

Request:
- [call] Calls /payments/api/charge with `order` from `order.id`, `badge`
  from `order.badge`, `amount` from `order.amount`.

Answers:
- [held], [paid] The order `order` is paid.
- [refused], [short] The order `order` is not.

## Reserve

After:
- /orders/operations/place-order/placed

Request:
- [call] Calls /stock/api/reserve with `order` from `order.id`, `product`
  from `order.product`, `quantity` from `order.quantity`.

Answers:
- [held], [reserved] The stock is held for the order `order`.
- [refused], [short] It is not, for the order `order`.

## Refund

After:
- /orders/operations/record-paid/to-refund
- /orders/operations/record-short/to-refund

Request:
- [call] Calls /payments/api/refund with `order` from `order.id`.

Answers:
- [nothing], [refunded] The money is back.

## Release

After:
- /orders/operations/record-reserved/to-release
- /orders/operations/record-unpaid/to-release

Request:
- [call] Calls /stock/api/release with `order` from `order.id`.

Answers:
- [nothing], [released] The stock is back.
