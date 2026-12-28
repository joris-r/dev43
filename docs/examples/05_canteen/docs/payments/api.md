# Payments: api

Part:
- /common/technical/payments

## Top up

Call:
- `POST /wallets/<badge>/top-up` with `{"amount": "20.00"}`

Runs:
- /payments/operations/top-up

Answers:
- [opened], [topped-up] 204.

## Charge

Runs:
- /payments/operations/charge

## Refund

Runs:
- /payments/operations/refund
