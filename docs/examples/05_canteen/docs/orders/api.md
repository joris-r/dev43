# Orders: api

Part:
- /common/technical/orders

## Place order

Call:
- `POST /orders` with `{"id": "till-3-0187", "badge": "4021", "product":
  "coffee", "quantity": 2, "amount": "3.00"}`

Runs:
- /orders/operations/place-order

Answers:
- [held], [placed] 202.

## Show order

Call:
- `GET /orders/<id>`

Runs:
- /orders/operations/show-order

Answers:
- [unknown] 404, error `unknown`.
- [shown] 200 with `{"status": "<status>"}`.

## Paid

Trigger:
- [first] On /orders/outbound/charge/paid.
- [again] On /orders/outbound/charge/held.

Runs:
- /orders/operations/record-paid

Answers:
- [known], [to-refund], [paid] Nothing.

## Unpaid

Trigger:
- [first] On /orders/outbound/charge/short.
- [again] On /orders/outbound/charge/refused.

Runs:
- /orders/operations/record-unpaid

Answers:
- [known], [to-release], [unpaid] Nothing.

## Reserved

Trigger:
- [first] On /orders/outbound/reserve/reserved.
- [again] On /orders/outbound/reserve/held.

Runs:
- /orders/operations/record-reserved

Answers:
- [known], [to-release], [reserved] Nothing.

## Short

Trigger:
- [first] On /orders/outbound/reserve/short.
- [again] On /orders/outbound/reserve/refused.

Runs:
- /orders/operations/record-short

Answers:
- [known], [to-refund], [short] Nothing.
