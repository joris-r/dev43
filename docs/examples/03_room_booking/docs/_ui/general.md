# Room booking: general

Inputs:
- `visitor`: the visitor of this browser.
- `now`: the server's clock, as /api/general gives it.

Statements:
- [normal] A field is put in the **normal form** of its type, when it
  has one, before its type is checked.

Outcomes:
- [unauthenticated] On any page, for an operation run by any event:
  goes to Page Log in, returning afterwards to the page left.
