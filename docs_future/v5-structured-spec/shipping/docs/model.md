# Model

## Parcel

What a customer sends.

One of:
- `letter`, an envelope up to 2 cm thick and 500 g.
- `box: /model/box`
- `tube: /model/tube`

## Box

- `weight: /model/weight`
- `length: /model/centimetres`
- `width: /model/centimetres`
- `height: /model/centimetres`

Definitions:
- [billed] The **billed weight** of a box: the greater of its weight
  and its volume in cm³ divided by 5,000, in kilograms.
- [too-large] A box is **too large** when its longest side is over
  120 cm, or its length plus twice its width plus twice its height is
  over 300 cm.

## Tube

A rolled document, in a cylinder.

- `weight: /model/weight`
- `length: /model/centimetres`
- `diameter: /model/centimetres`

Definitions:
- [too-large] A tube is **too large** when its length is over 150 cm
  or its diameter over 20 cm.

## Weight

In kilograms.

- A `decimal`.

Invariants:
- [positive] Over 0, with at most 3 decimals.

## Centimetres

- An `integer`.

Invariants:
- [positive] Over 0.

## Country

- A `string`.

Invariants:
- [code] A code of ISO 3166-1 alpha-2, in upper case.

Definitions:
- [normal] The **normal form** of a string: the string trimmed and in
  upper case.
- [zone] The **zone** of a country, a /model/zone:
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

In euros.

- A `decimal`.

Invariants:
- [cents] At least 0, with at most 2 decimals.

Definitions:
- [letter] The **letter price** and its **delivery days**, by zone,
  standard service only:

  | Zone       | Price | Days |
  |------------|-------|------|
  | `domestic` | 1.50  | 2    |
  | `eu`       | 3.00  | 5    |
  | `world`    | 4.50  | 10   |

- [base] The **base price**, the **price per kilogram** and the
  **delivery days** of a box or a tube, by zone and service:

  | Zone       | Service    | Base  | Per kg | Days |
  |------------|------------|-------|--------|------|
  | `domestic` | `standard` | 5.00  | 1.00   | 2    |
  | `domestic` | `express`  | 9.00  | 1.50   | 1    |
  | `eu`       | `standard` | 12.00 | 2.50   | 4    |
  | `eu`       | `express`  | 20.00 | 4.00   | 2    |
  | `world`    | `standard` | 25.00 | 6.00   | 8    |
