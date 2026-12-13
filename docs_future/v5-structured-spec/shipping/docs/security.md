# Security

## Assets

- The availability of the quote for the website.

## Actors

- Website visitor: anonymous, through the website.
- Counter staff: through the command `ship`, on their workstation;
  trusted.

## Boundaries

- Website to server.

## Threats

### Website to server

- [flood] A visitor sends many requests to make the quote unavailable.
  - Mitigated by the carrier's gateway, which limits requests per
    address.
    - !
- [large-body] A request with a huge body exhausts the server.
  - Mitigated: bodies over 4 KiB refused.
    - /api/general/size
