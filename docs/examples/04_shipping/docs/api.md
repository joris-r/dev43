# Shipping quote: api

Statements:
- [http] JSON bodies, UTF-8; no authentication.
- [size] A body over 4 KiB: 413, with no body.
- [normal] A value goes through the definition `normal-<type>` of its
  type, `<type>` the name of the type, when it has one, before its
  type is checked.
- [invalid] A body not of the input types: 400,
  `{"error": "invalid", "field": "<field>"}`, `<field>` being the
  first such field, in the order of the inputs; no operation runs.
- [parcel] A parcel is an object whose `kind` is `letter`, `box` or
  `tube`, with the fields of its variant beside it:
  `{"kind": "box", "weight": 2.5, "length": 40, "width": 30, "height": 20}`.
- [cli] Counter staff run `ship <command>`; messages go to standard
  output, errors to standard error.
- [usage] A command with an argument missing or not of its type prints
  its usage, exit code 2; no operation runs.

## Quote

Call:
- `POST /api/quote` with
  `{"parcel": <parcel>, "to": <country>, "service": <service>}`

Runs:
- /operations/quote

Answers:
- [too-heavy] 422, `{"error": "too-heavy", "max_kg": 30}`.
- [too-large] 422, `{"error": "too-large"}`.
- [no-express] 422, `{"error": "no-express"}`.
- [letter] 200 with `{"price": "<price>", "days": <days>}`, the price
  as a string with two decimals.
- [parcel] 200 with `{"price": "<price>", "days": <days>}`, the price
  as a string with two decimals.

## Quote, by command

Call:
- `ship quote letter <country> [--express]`
- `ship quote box <weight> <length>x<width>x<height> <country> [--express]`
- `ship quote tube <weight> <length>x<diameter> <country> [--express]`

Runs:
- /operations/quote

With:
- `service`: `express` with `--express`, `standard` without it.

Answers:
- [too-heavy] Prints `Too heavy: 30 kg at most.`; exit code 1.
- [too-large] Prints `Too large for this service.`; exit code 1.
- [no-express] Prints `No express service for this shipment.`; exit
  code 1.
- [letter] Prints `<price> EUR, <days> days.`; exit code 0.
- [parcel] Prints `<price> EUR, <days> days.`; exit code 0.
