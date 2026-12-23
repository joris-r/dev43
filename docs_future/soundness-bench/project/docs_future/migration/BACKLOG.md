# Migration

Mutant: the due-dates migration no longer gives a due date to the
tools already lent.

## Expected finding

[migration] on /migrations/due-dates/due: a tool lent before the
migration ends with a borrower and no due date, breaking
/model/tool/due.
