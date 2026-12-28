# Payments: model

## Payments

Part:
- /common/technical/payments

State:
- `wallets: set of /payments/model/wallet`
- `payments: set of /payments/model/payment`

Invariants:
- [one-wallet] No two wallets have the same `badge`.
- [one-payment] No two payments have the same `order`.

## Wallet

What a member of the staff has prepaid.

Entity:
- `badge: string`, the number on their badge.
- `balance: decimal`, in euros.

Invariants:
- [positive] `balance` is not below 0.

## Payment

What was asked for an order, and what became of it.

Entity:
- `order: string`, the id of the order.
- `badge: string`
- `amount: /payments/model/amount`
- `status: one of paid, refused, refunded`

## Amount

In euros.

Subset of:
- `decimal`

Invariants:
- [cents] Over 0, with at most two decimals.
