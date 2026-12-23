# Members: operations

Initial state:
- [empty] No member.

## Add member

Inputs:
- `name: string`
- `email: string`

Cases:
1. [unnamed] When `name` is empty.
2. [taken] When a member has `email`.
3. [added] Otherwise:
   - Effect: a new member `<member>`, with `name`, `email` and a
     token no member has.
   - Result: `member: /members/model/member`, `<member>`.

## Remove member

Inputs:
- `member: /members/model/member`

Cases:
1. [unknown] When `member` names no member.
2. [removed] Otherwise:
   - Effect: `member` is no longer a member.
