# Shed: operations

Initial state:
- [empty] The shed holds no tool.

## Add tool

Inputs:
- `name: string`

Cases:
1. [unnamed] When `name` is empty.
2. [added] Otherwise:
   - Effect: a new tool `<tool>`, with `name`, no borrower and no due
     date, is in the shed.
   - Result: `tool: /model/tool`, `<tool>`.

## Member request

Purpose:
- What every call of a member runs first.

Inputs:
- `caller: optional /members/model/member`

Cases:
1. [anonymous] When `caller` is none.
2. [member] Otherwise:
   - Effect: free.
   - Result: free.

## Borrow

Extends:
- /operations/member-request

Inputs:
- `caller: optional /members/model/member`
- `tool: /model/tool`
- `today: date`

Cases:
1. [anonymous] /operations/member-request/anonymous applies.
2. [unknown] When `tool` names no tool.
3. [lent] When `tool` has a borrower.
4. [limit] When `borrowed(caller, state.tools)` is 3.
5. [borrowed] Otherwise:
   - Effect: `tool` has `caller` as its borrower, and is due 14 days
     after `today`.
   - Result: `tool: /model/tool`, `tool`.

## Return

Extends:
- /operations/member-request

Inputs:
- `caller: optional /members/model/member`
- `tool: /model/tool`

Cases:
1. [anonymous] /operations/member-request/anonymous applies.
2. [unknown] When `tool` names no tool.
3. [not-borrower] When the borrower of `tool` is not `caller`.
4. [returned] Otherwise:
   - Effect: `tool` has no borrower and no due date.
   - Result: `tool: /model/tool`, `tool`.

## Remind

Inputs:
- `today: date`

Cases:
- [listed] Result: `overdue: set of /model/tool`, the tools due before
  `today`.

## Remove member

Extends:
- /members/operations/remove-member

Inputs:
- `member: /members/model/member`

Cases:
1. [unknown] /members/operations/remove-member/unknown applies.
2. [removed] /members/operations/remove-member/removed applies, and:
   - Effect: each tool `member` borrows has no borrower and no
     due date.
