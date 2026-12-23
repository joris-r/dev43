# Threat coverage

Mutant: the threat of a member borrowing or returning another
member's tool is removed.

## Expected finding

[threat-coverage] on the boundary /security/members-api: no threat
covers a member borrowing or returning a tool another member borrows,
through /operations/borrow or /operations/return.
