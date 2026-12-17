# Kanban: security

Assets:
- The cards, which only the user reads and changes.

Actors:
- A foreign page: a page of another site, open in the user's browser.
- A local program: any other program on the user's machine.

## The HTTP interface

Exposes:
- The cards, for the user's page, foreign pages and local programs.

Threats:
- [foreign-page] A foreign page reads or changes the cards.
  - Mitigated: the server listens on the loopback alone, and refuses
    a foreign `Host` or `Origin`.
    - /technical/general/loopback
    - /api/general/origin
- [!local-request] A local program reads or changes the cards through
  the HTTP interface.
  - Accepted: every card, for any program the user runs.

## The database

Exposes:
- `kanban.db`, for local programs.

Threats:
- [!local-db] A local program reads or changes `kanban.db`.
  - Accepted: every card, for any program the user runs.
