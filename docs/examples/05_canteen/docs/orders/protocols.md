# Orders: protocols

## Settle an order

An order needs two services, and no operation can change both at once.

Goal:
- Once every send of an order is answered, it is in one of two ways:
  - confirmed: /payments/model/payments holds its payment, `paid`, and
    /stock/model/stock its reservation, `reserved`;
  - cancelled: neither does.

How:
1. /orders/operations/place-order sends /orders/outbound/charge and
   /orders/outbound/reserve, in any order.
2. Each answer is recorded in the order, by the operation that
   /orders/api/paid, /orders/api/unpaid, /orders/api/reserved or
   /orders/api/short runs.
3. When one is refused and the other accepted, whichever comes last sends
   /orders/outbound/refund or /orders/outbound/release.

Breaks:
- [twice] An answer is lost, and the request sent again: the second finds the
  payment or the reservation of the first, `held`, and takes nothing more.
- [late-copy] A copy of a request arrives after the refund or the release:
  the payment or the reservation is kept, `refunded` or `released`, so it is
  `held` and takes nothing.
- [late-copy-refused] A copy arrives after a refusal, once there is money or
  stock again: the refusal is kept, and given again.
- [late-acceptance] One is accepted after the other was refused: it is given
  back, by `to-refund` or `to-release`.
- [stopped] Orders stops before an answer: it sends again at its next start.
- A service is stopped for long. Accepted: the order stays pending, and its
  money or its stock taken, until the service is back.
