# Common: technical

Stack:
- Go, one binary and one PostgreSQL database per service.
- [!network] The company's network, run by its IT team, lets only the tills
  and the services reach a service.

Architecture:
- Orders calls the two others; they call nothing.
- `orders/`, `payments/` and `stock/`, one folder per service; `e2e/`, the
  tests of the three together.

Channels:
- [!orders-payments] Orders to Payments, over HTTP: a request or its answer
  may be lost, or late without limit; a copy may arrive long after.
- [!orders-stock] Orders to Stock, over HTTP: as
  /common/technical/general/orders-payments.

Conventions:
- Each operation runs in one serializable transaction.

Test levels:
- Service: Go's tests on one service and its database, the others being fakes
  that lose, delay and repeat messages; it observes the answers, the state and
  the calls sent, and cannot observe the three services together.
- End-to-end: the three services running; it observes the scenarios.

Test budget:
- Service: at most 1 min on 4 cores.
- End-to-end: at most 2 min on 4 cores.

Checks:
- Full: `make check`, running the tests, go vet and govulncheck.

## Orders

Carries the orders, and what is known of their payment and their stock.

Instances:
- one

## Payments

Carries the wallets and the payments.

Instances:
- one

## Stock

Carries the products and what is held of them.

Instances:
- one
