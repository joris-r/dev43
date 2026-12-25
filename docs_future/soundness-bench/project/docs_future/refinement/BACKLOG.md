# Refinement

Mutant: removing a member no longer frees the tools they borrow.

## Expected finding

[refinement] or [dependents] on /operations/remove-member (or the case
it cites, /members/operations/remove-member/removed): removing a
member who borrows a tool leaves that tool with a due date and no
borrower, breaking /model/tool/due.
