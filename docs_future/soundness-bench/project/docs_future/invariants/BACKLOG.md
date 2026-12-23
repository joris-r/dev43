# Invariants

Mutant: the borrow limit guard reads 4 in place of 3.

## Expected finding

[invariants] on /operations/borrow/borrowed (or its guard
/operations/borrow/limit): a member holding 3 tools can borrow a 4th,
breaking /model/state/limit.
