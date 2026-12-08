# Structured specification

Exploratory draft, a possible Dev43 5.

The draft is [layout-v5.md](layout-v5.md); for comparison,
[the structure today](layout-v4.md).

## Problem

Agents read and write the specification well. The human finds it
harder and harder to read: the text is too dense. Nested lists were
enough while projects were small. Gilda has outgrown them.

Examples from Gilda:

- `/core/operations/general/malformed`: one sentence of 70 words.
  It holds four kinds of input validity, one exclusion and one
  exception.
- `/core/operations/general/suffixes`: an algorithm written as one
  sentence. It holds a trigger, a two-part condition, who gets
  renamed, how the new name is built, and an order left free. Whose
  member name is cut is not clear.
- Every operation repeats its role and the refusals shared with
  others, as cases citing `## General`; the role of an operation is
  lost among its cases.

## Experiments

Both predate the present form of cases, and name its former
candidates by letter (listed here at commit `5d4b6bb`).

- [gilda-rewrites.md](gilda-rewrites.md): the densest rules of Gilda,
  rewritten.
- [trial/](trial/README.md): Minikan, rewritten before operations
  were separated from interfaces.

## Next

1. A test case from scratch, written in the form of
   [layout-v5.md](layout-v5.md). Suggested: a small room booking app,
   with accounts, a web page, a confirmation email and a nightly
   cleanup. It uses the three interfaces, access chains and extension
   between domains.
2. If convinced: the rules in the skills and `check.py` on a branch.
