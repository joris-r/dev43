# Shipping quote: api-http

Part:
- /common/technical/server

Format:
- JSON bodies, UTF-8; no authentication.
- [normal] A value goes through the definition `normal-<type>` of its
  type, `<type>` the name of the type, when it has one, before its
  type is checked.
- [parcel] A parcel is an object whose `kind` is `letter`, `box` or
  `tube`, with the fields of its variant beside it:
  `{"kind": "box", "weight": 2.5, "length": 40, "width": 30, "height": 20}`.

Invalid:
1. [size] When a body is over 4 KiB: 413, with no body.
2. [invalid] When a body is not of the input types: 400,
   `{"error": "invalid", "field": "<field>"}`, `<field>` being the
   first such field, in the order of the inputs.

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
