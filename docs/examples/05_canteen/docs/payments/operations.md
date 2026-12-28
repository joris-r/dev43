# Payments: operations

Part:
- /common/technical/payments

Initial state:
- [empty] No wallet and no payment.

## Top up

Inputs:
- `badge: string`
- `amount: /payments/model/amount`

Cases:
1. [opened] When no wallet has `badge`:
   - Effect: a new wallet, with `badge`, its `balance` being `amount`.
2. [topped-up] Otherwise:
   - Effect: the wallet with `badge` has `amount` more.

## Charge

Inputs:
- `order: string`
- `badge: string`
- `amount: /payments/model/amount`

Cases:
1. [refused] When a payment `<payment>` has `order`, and
   `<payment>.status` is `refused`.
2. [held] When a payment has `order`.
3. [short] When no wallet has `badge` and a `balance` of `amount` or more:
   - Effect: a new payment, with `order`, `badge` and `amount`, `refused`.
4. [paid] Otherwise:
   - Effect:
     - the wallet with `badge` has `amount` less;
     - a new payment, with `order`, `badge` and `amount`, `paid`.

## Refund

Inputs:
- `order: string`

Cases:
1. [nothing] When no payment with `order` is `paid`.
2. [refunded] Otherwise:
   - Effect:
     - the payment `<payment>` with `order` is `refunded`;
     - the wallet with `<payment>.badge` has `<payment>.amount` more.
