# Room booking: general

Part:
- /common/technical/tab

Rules:
- [normal] A field goes through the definition `normal-<type>` of its
  type, `<type>` the name of the type, when it has one, before its
  type is checked.

Default outcomes:
- [unauthenticated] On any page, for a call of any event:
  goes to Page Log in, returning afterwards to the page left.
