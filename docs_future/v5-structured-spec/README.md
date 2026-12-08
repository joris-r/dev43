# Structured specification

Exploratory draft, a possible Dev43 5.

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

## Decided

- The goal is human reading, through a clearer visual structure.
- The language stays prose: no formal notation, no executable
  specification.
- More lines for the same words is not a cost.

## Candidates

- A. Types carry their validity and normalization; inputs declare
  a type, and the general rules shrink to one line.
- B. Definitions are named, citable items: member name, variant,
  obsolete, registration count, granted.
- C. One clause per line: a condition, then its outcome. A compound
  condition becomes an "any of:" or "all of:" list. An exception
  gets its own line.
- D. Named placeholders (`N`, `<base>`) for a value a rule speaks of
  more than once.
- E. Lists where items share a shape: the operation named once,
  its cases by tag alone; what shows, grouped by state. Tables
  wider than the text wrap in the editor: rejected.
- F. A grammar of these shapes, checked by `check.py`.
- G. `###` groups in a section, in place of a prefix every rule
  repeats; the path stays file, `##` section, tag.

## Original examples

From Gilda's `docs/core/model.md`:

```
## Name

A string naming an association or a user.

- [trimmed] Neither empty nor starting or ending with a blank
  character.
- [long] At most 100 characters (Unicode code points).
```

From Gilda's `docs/core/operations.md`, `## General`:

```
- [malformed] An input other than `user` and `association` missing or
  not of its type, a display name, a local name or a name whose trimmed
  form is not a /core/model/name, or an email that is not valid or is
  longer than /core/model/user/email-long allows: refused. An id naming
  nothing, whatever its form, is not malformed when a case refuses it
  for that.
- [trimmed] A display name, a local name or a name given is stored as
  its trimmed form.
```

```
- [suffixes] In an operation that applies it, a member gets a member
  name in an association where another member has the same member
  name, or another member whose display name is the same as the
  member's member name has a variant of it as member name: each other
  member who has the same member name gets as local name their member
  name followed by `-<n>`, then the member does. The member name is
  first cut to its longest start that, followed by `-<n>`, fits
  /core/model/name/long, and trimmed; each `<n>` is the smallest number
  from 1 such that no member there has a member name the same as the
  result. The order among those members is left free.
```

## Rewrites of the examples

`malformed`, with A:

```
## Name
...
- [input] Given as input: valid when its trimmed form is a Name;
  stored as that trimmed form.

## Email
- [input] Valid as an email, at most 320 characters.

## Id
- [input] Any string; one naming nothing is refused by a case of
  the operation, not as malformed.
```

```
- [malformed] An input missing, or not valid for its type: refused.
```

`suffixes`, with C and D:

```
- [suffixes] In an operation that applies it, when a member gets
  the member name N in an association:
  - Clash, any of:
    - another member there has a member name the same as N;
    - another member whose display name is the same as N has a
      variant of N as member name.
  - On a clash, each other member whose member name is the same
    as N, then the member, gets the local name `<base>-<n>`:
    - <base>: their member name, cut to its longest start such
      that `<base>-<n>` fits /core/model/name/long, then trimmed;
    - <n>: the smallest number from 1 such that no member there
      has a member name the same as `<base>-<n>`.
  - The order among the renamed members is left free.
```

## Next

Done: rewrites of the densest rules of Gilda, with their findings, in
[gilda-rewrites.md](gilda-rewrites.md).

Then: choose the candidates that help the reading, and settle the
open points of the rewrites.
