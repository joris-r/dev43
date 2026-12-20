# Shipping quote: operations

## Quote

Inputs:
- `parcel: /model/parcel`
- `to: /model/country`
- `service: /model/service`

Definitions:
- [extra-kilograms] `extra-kilograms(weight: decimal): integer`: the
  number of kilograms of `weight` beyond the first, each started one
  counted whole.

Cases:
1. [too-heavy] When `parcel` is a box or a tube whose weight is over
   30 kg.
2. [too-large] When `too-large(parcel)`.
3. [no-express]
   - When all of:
     - `service` is `express`;
     - any of:
       - `parcel` is a letter;
       - `zone(to)` is `world`.
4. [letter] When `parcel` is a letter:
   - Result:
     - `price: /model/price`, `letter-price(zone(to))`;
     - `days: integer`, `letter-days(zone(to))`.
5. [parcel] Otherwise:
   - Result:
     - `price: /model/price`, `rate(zone(to), service).base` plus
       `rate(zone(to), service).per_kilogram` times
       `extra-kilograms(priced-weight(parcel))`;
     - `days: integer`, `rate(zone(to), service).days`.
