# Shipping quote: security

Assets:
- Availability: the quote answers the website.

Actors:
- Visitor: anyone on the website, anonymous.

## Website to server

Exposes:
- Availability, for Visitor: the call of the quote.

Threats:
- [!flood] A visitor makes the quote unavailable, by many requests or
  huge ones.
  - Mitigated: the carrier's gateway limits requests per address, and
    bodies over 4 KiB are refused.
    - /common/technical/general/gateway
    - /api-http/general/size
  - Accepted: an outage as long as someone sends requests from many
    addresses.
