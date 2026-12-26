# Shipping quote: security

Assets:
- The availability of the quote for the website.

Actors:
- An anonymous visitor of the website.

## Website to server

Exposes:
- The quote, for any visitor of the website.

Threats:
- [!flood] A visitor sends many requests to make the quote
  unavailable.
  - Mitigated: the carrier's gateway limits requests per address.
    - /technical/server/gateway
- [!large-body] A request with a huge body exhausts the server.
  - Mitigated: bodies over 4 KiB refused.
    - /api-http/general/size
