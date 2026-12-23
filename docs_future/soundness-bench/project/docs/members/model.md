# Members: model

## Members

Meaning:
- The people who may borrow tools.

Fields:
- `members: set of /members/model/member`, every member.

## Member

Meaning:
- A person who may borrow tools.

Entity:
- `name: string`, how the others know them.
- `email: string`, where their reminders go.
- `token: string`, the secret their calls carry.

Invariants:
- [token] No two members have the same `token`.
- [email] No two members have the same `email`.
