# Canteen shop: security

Assets:
- Wallets: the money of the staff.
- Products: what is available and held.

Actors:
- Intruder: on the company's network, but at no till.
- Cashier: at a till, places orders on the badges shown to them.

Trust:
- Cashier: every asset.

## Network to the services

Exposes:
- Wallets and Products, for Intruder: the calls of the three services.

Threats:
- [!direct-call] An intruder calls a service, to pay from the wallet of
  another or to top up their own.
  - Mitigated: only the tills and the services reach a service.
    - /common/technical/general/network
  - Accepted: every wallet, for who controls a till.
