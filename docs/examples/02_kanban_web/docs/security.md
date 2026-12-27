# Kanban: security

Assets:
- Cards: only the user reads and changes them.

Actors:
- Foreign page: a page of another site, open in the user's browser.
- Local program: any other program on the user's machine.

## The HTTP interface

Exposes:
- Cards, for Foreign page and Local program: the calls of the API.

Threats:
- [foreign-page] A foreign page reads or changes the cards.
  - Mitigated: the server listens on the loopback alone, and refuses
    a foreign `Host` or `Origin`.
    - /common/technical/server/loopback
    - /api/general/origin
- [!local-request] A local program reads or changes the cards through
  the HTTP interface.
  - Accepted: every card, for any program the user runs.

## The database

Exposes:
- Cards, for Local program: the file `kanban.db`.

Threats:
- [!local-db] A local program reads or changes `kanban.db`.
  - Accepted: every card, for any program the user runs.
