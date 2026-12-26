# Room booking: general

Part:
- /technical/pages

Inputs:
- `visitor`: the visitor of this browser.
- `now`: the server's clock, as /api-http/general gives it.

Statements:
- [normal] A field goes through the definition `normal-<type>` of its
  type, `<type>` the name of the type, when it has one, before its
  type is checked.

Outcomes:
- [unauthenticated] On any page, for an operation run by any event:
  goes to Page Log in, returning afterwards to the page left.
