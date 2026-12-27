# Room booking: general

Part:
- /common/technical/pages

Default inputs:
- `visitor`: the visitor of this browser.
- `now`: the server's clock, as /api-http/general gives it.

Rules:
- [normal] A field goes through the definition `normal-<type>` of its
  type, `<type>` the name of the type, when it has one, before its
  type is checked.

Default outcomes:
- [unauthenticated] On any page, for an operation run by any event:
  goes to Page Log in, returning afterwards to the page left.
