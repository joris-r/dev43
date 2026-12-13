# Operations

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
   30 kg:
   - Change: skip.
   - Result: none.
2. [too-large] When `parcel` is a box or a tube **too large**:
   - Change: skip.
   - Result: none.
3. [no-express] When `service` is `express`, and `parcel` is a
   letter or the **zone** of `to` is `world`:
   - Change: skip.
   - Result: none.
4. [letter] When `parcel` is a letter:
   - Change: skip.
   - Result:
     - `price: /model/price`, the **letter price** of the **zone** of
       `to`;
     - `days: integer`, its **delivery days**.
5. [parcel] Otherwise:
   - Change: skip.
   - Result:
     - `price: /model/price`, the **base price** plus the **price per
       kilogram** times the **extra kilograms**, for the **zone** of
       `to` and `service`;
     - `days: integer`, the **delivery days** for them.
