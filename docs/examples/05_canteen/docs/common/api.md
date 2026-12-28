# Common: api

Format:
- JSON in the bodies.
- A call without `Call:` is answered by the name of its case and its result;
  its route and its format are left free.
- [error] An answer naming an error reads `{"error": "<error>"}`.

Invalid:
- [malformed] When an input is missing or not of its type: 422, error
  `malformed`.
