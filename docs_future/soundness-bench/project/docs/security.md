# Shed: security

Assets:
- The loans: who has which tool.
- The members' tokens.

Actors:
- An anonymous attacker on the internet.
- A member acting on another member's loan.
- The operator, who runs the server and its commands.

Trust:
- Every member trusts the operator.

## Members API

Exposes:
- The HTTP calls of `api.md`, for anyone, and for members by their
  token.

Threats:
- [!guess] An attacker guesses a member's token.
  - Mitigated: tokens too long to guess.
    - /technical/general/token
- [!anonymous] An attacker without a token borrows or returns a tool.
  - Mitigated: every call of a member refuses a call without one.
    - /operations/borrow/anonymous
    - /operations/return/anonymous
- [!other-loan] A member borrows or returns a tool another member
  borrows.
  - Mitigated: a lent tool is not borrowed again, and only its
    borrower returns it.
    - /operations/borrow/lent
    - /operations/return/not-borrower
- [!hoarding] A member borrows every tool.
  - Mitigated: a member borrows at most 3 tools.
    - /operations/borrow/limit
  - Accepted: 3 tools for each member.
