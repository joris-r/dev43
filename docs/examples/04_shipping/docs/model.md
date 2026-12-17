# Shipping quote: model

## Parcel

Meaning:
- What a customer sends.

One of:
- `letter`, an envelope up to 2 cm thick and 500 g.
- `box: /model/box`
- `tube: /model/tube`

## Box

Fields:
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

Meaning:
- A rolled document, in a cylinder.

Fields:
- `weight: /model/weight`
- `length: /model/centimetres`
- `diameter: /model/centimetres`

Definitions:
- [too-large] A tube is **too large** when its length is over 150 cm
  or its diameter over 20 cm.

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

Meaning:
- In euros.

Subset of:
- `decimal`

Invariants:
- [cents] At least 0, with at most 2 decimals.

Definitions:
- [letter] The **letter price** and its **delivery days**, by zone,
  standard service only:
  - `domestic`: 1.50, 2 days;
  - `eu`: 3.00, 5 days;
  - `world`: 4.50, 10 days.
- [base] The **base price**, the **price per kilogram** and the
  **delivery days** of a box or a tube, by zone and service:
  - `domestic`, `standard`: 5.00, 1.00, 2 days;
  - `domestic`, `express`: 9.00, 1.50, 1 day;
  - `eu`, `standard`: 12.00, 2.50, 4 days;
  - `eu`, `express`: 20.00, 4.00, 2 days;
  - `world`, `standard`: 25.00, 6.00, 8 days.
