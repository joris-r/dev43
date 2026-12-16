# Structured specification

Exploratory draft, a possible Dev43 5.

The form is now in [docs/specification/](../../docs/specification/README.md)
and [docs/future.md](../../docs/future.md); for comparison,
[the structure of v4](layout-v4.md).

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

## Migration to 5

- Paths that move, e.g. a threat under a `###` group: rewrite their
  citations; `check.py` reports each one left.
- An operation run once on stored data, e.g. Gilda's `## Migrate
  <x>` with `Trigger: once`, becomes a migration of `migrations.md`:
  its `Trigger:` becomes `Earlier:`, chained by `After:`.

## Next

1. Settle the findings of the test cases in
   [docs/specification/](../../docs/specification/README.md):
   [shipping/](shipping/README.md) (no state). Room booking (state)
   is settled, now
   [an example](../../docs/examples/03_room_booking/docs/README.md).
2. If convinced: the rules in the skills and `check.py` on a branch.
3. ~~Migrations: a document of their own, from one model to the next.~~
   Done: [migrations.md](../../docs/specification/migrations.md).
4. Partial mode: the form of an `unspecified` case among numbered
   cases, and how it differs from `free`.
