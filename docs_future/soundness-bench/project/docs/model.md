# Shed: model

## State

Meaning:
- Everything the shed stores.

Fields:
- `tools: set of /model/tool`, every tool of the shed.

Invariants:
- [limit] No member is the borrower of more than 3 tools.

Definitions:
- [borrowed] `borrowed(member: /members/model/member, tools: set of /model/tool): integer`:
  the number of tools of `tools` whose borrower is `member`.

## Tool

Meaning:
- A tool members may borrow.

Entity:
- `name: string`, how members know it.
- `borrower: optional /members/model/member`, the member who has
  it, none when it is in the shed.
- `due: optional date`, when it must be back.

Invariants:
- [due] `due` is none exactly when `borrower` is none.
