# Shipping quote: operations

## Quote

Inputs:
- `parcel: /model/parcel`
- `to: /model/country`
- `service: /model/service`

Definitions:
- [weight] The **weight**: the **billed weight** of a box, the weight
  of a tube.
- [extra] The **extra kilograms**: the number of kilograms, each
  started one counted whole, of the **weight** beyond the first.

Cases:
1. [too-heavy] When `parcel` is a box or a tube whose weight is over
   30 kg.
2. [too-large] When `parcel` is a box or a tube **too large**.
3. [no-express]
   - When all of:
     - `service` is `express`;
     - any of:
       - `parcel` is a letter;
       - the **zone** of `to` is `world`.
4. [letter] When `parcel` is a letter:
   - Result:
     - `price: /model/price`, the **letter price** of the **zone** of
       `to`;
     - `days: integer`, its **delivery days**.
5. [parcel] Otherwise:
   - Result:
     - `price: /model/price`, the **base price** plus the **price per
       kilogram** times the **extra kilograms**, for the **zone** of
       `to` and `service`;
     - `days: integer`, the **delivery days** for them.
