# Canteen shop: index

The canteens of a company sell from one stock, to staff who pay from a
prepaid wallet. A till places an order; it is confirmed once it is both paid
and in stock, and leaves nothing taken otherwise.

Non-goals:
- Changing an order once placed.
- Opening hours, menus, receipts.

Depends on:
- [/common](common/README.md): how the software is built and tested.
- [/orders](orders/README.md): the orders, and how one is settled.
- [/payments](payments/README.md): the wallets and what is paid from them.
- [/stock](stock/README.md): the products and what is held for an order.

Documents:
- [security.md](security.md): threat model.
- [scenarios.md](scenarios.md): end-to-end scenarios.
