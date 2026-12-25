# Shipping quote: model

## Parcel

Meaning:
- What a customer sends.

One of:
- `letter`, an envelope up to 2 cm thick and 500 g.
- `box: /model/box`
- `tube: /model/tube`

Definitions:
- [too-large] `too-large(parcel: /model/parcel): boolean`:
  - a box: its longest side is over 120 cm, or its length plus twice
    its width plus twice its height is over 300 cm;
  - a tube: its length is over 150 cm or its diameter over 20 cm;
  - a letter: `false`.
- [priced-weight] `priced-weight(parcel: /model/parcel): optional decimal`:
  in kilograms:
  - a box: the greater of its weight and its volume in cm³ divided by
    5,000;
  - a tube: its weight;
  - a letter: none.

## Box

Fields:
- `weight: /model/weight`
- `length: /model/centimetres`
- `width: /model/centimetres`
- `height: /model/centimetres`

## Tube

Meaning:
- A rolled document, in a cylinder.

Fields:
- `weight: /model/weight`
- `length: /model/centimetres`
- `diameter: /model/centimetres`

## Weight

Meaning:
- In kilograms.

Subset of:
- `decimal`

Invariants:
- [positive] Over 0, with at most 3 decimals.

## Centimetres

Subset of:
- `integer`

Invariants:
- [positive] Over 0.

## Country

Subset of:
- `string`

Invariants:
- [code] A code of ISO 3166-1 alpha-2, in upper case.

Definitions:
- [normal-country] `normal-country(text: string): string`: `text`
  trimmed and in upper case.
- [zone] `zone(country: /model/country): /model/zone`:
  1. `domestic` for `FR`;
  2. `eu` for a member of the European Union: `AT`, `BE`, `BG`, `CY`,
     `CZ`, `DE`, `DK`, `EE`, `ES`, `FI`, `GR`, `HR`, `HU`, `IE`, `IT`,
     `LT`, `LU`, `LV`, `MT`, `NL`, `PL`, `PT`, `RO`, `SE`, `SI`, `SK`;
  3. `world` otherwise.

## Service

One of:
- `standard`
- `express`

## Zone

One of:
- `domestic`
- `eu`
- `world`

## Price

Meaning:
- In euros.

Subset of:
- `decimal`

Invariants:
- [cents] At least 0, with at most 2 decimals.

Definitions:
- [letter-price] `letter-price(zone: /model/zone): /model/price`:
  - `domestic`: 1.50;
  - `eu`: 3.00;
  - `world`: 4.50.
- [letter-days] `letter-days(zone: /model/zone): integer`: the
  delivery days of a letter:
  - `domestic`: 2;
  - `eu`: 5;
  - `world`: 10.

## Rate

Meaning:
- What a box or a tube costs, and how long it takes.

Fields:
- `base: /model/price`, up to the first kilogram.
- `per_kilogram: /model/price`, for each kilogram beyond.
- `days: integer`, the delivery days.

Definitions:
- [rate] `rate(zone: /model/zone, service: /model/service): optional /model/rate`:
  its `base`, `per_kilogram` and `days`:
  - `domestic`, `standard`: 5.00, 1.00, 2 days;
  - `domestic`, `express`: 9.00, 1.50, 1 day;
  - `eu`, `standard`: 12.00, 2.50, 4 days;
  - `eu`, `express`: 20.00, 4.00, 2 days;
  - `world`, `standard`: 25.00, 6.00, 8 days;
  - `world`, `express`: none.
