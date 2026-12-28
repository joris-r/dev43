# Stock: operations

Part:
- /common/technical/stock

Initial state:
- [empty] No product and no reservation.

## Restock

Inputs:
- `product: string`
- `quantity: /stock/model/quantity`

Cases:
1. [added] When no product has the name `product`:
   - Effect: a new product, with the name `product`, `quantity` of it
     `available`.
2. [restocked] Otherwise:
   - Effect: the product with the name `product` has `quantity` more
     `available`.

## Reserve

Inputs:
- `order: string`
- `product: string`
- `quantity: /stock/model/quantity`

Cases:
1. [refused] When a reservation `<reservation>` has `order`, and
   `<reservation>.status` is `refused`.
2. [held] When a reservation has `order`.
3. [short] When no product has the name `product` and `quantity` or more
   `available`:
   - Effect: a new reservation, with `order`, `product` and `quantity`,
     `refused`.
4. [reserved] Otherwise:
   - Effect:
     - the product with the name `product` has `quantity` less `available`;
     - a new reservation, with `order`, `product` and `quantity`,
       `reserved`.

## Release

Inputs:
- `order: string`

Cases:
1. [nothing] When no reservation with `order` is `reserved`.
2. [released] Otherwise:
   - Effect:
     - the reservation `<reservation>` with `order` is `released`;
     - the product with the name `<reservation>.product` has
       `<reservation>.quantity` more `available`.
