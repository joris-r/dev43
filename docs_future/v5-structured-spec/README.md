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
- Every operation repeats its role and the refusals shared with
  others, as cases citing `## General`; the role of an operation is
  lost among its cases.

## Decided

- The goal is human reading, through a clearer visual structure.
- The language stays prose: no formal notation, no executable
  specification.
- More lines for the same words is not a cost.

## Candidates

Layout:

- A. Types carry their validity and normalization. An input
  declaring a type means, by Dev43, that a value not of that type is
  refused: the project states what each type accepts, never the
  refusal. The framework implements it, e.g. Litestar's schema
  validation.
- B. Definitions are named, citable items: member name, variant,
  obsolete, registration count. An operation may have definitions
  of its own, for a value its cases compute and its statements use.
- C. One clause per line: a condition, then its outcome. A compound
  condition becomes a list, in one of three shapes:
  - "any of:";
  - "all of:";
  - "the first that holds:", numbered.

  An exception gets its own line. An example follows the rules it
  illustrates.
- D. Named placeholders (`N`, `<base>`) for a value a rule speaks of
  more than once.
- E. Lists where items share a shape: the operation named once
  ("runs X, by its case:"), then its cases by tag alone.
- F. `###` groups in a section, in place of a prefix every rule
  repeats; the path stays file, `##` section, tag.
- G. List types carry meaning:
  - numbered: an order, of display ("top to bottom") or of
    evaluation ("the first that holds");
  - bulleted: rules, or a set without order.

  What an element holds is a numbered list, its rules a bulleted
  list after it: a rule never sits in a list of contents.

Structure:

- H. One relation between operations, extension, as in Event-B:
  - same name: the same operation, its effects combined with those
    of the operation it extends, e.g. `task`'s Delete user deleting
    the user's tasks;
  - new name: a new operation, starting with the cases of the one
    it extends, then its own;
  - an abstract operation is one that nothing runs, extended under
    other names; its last case leaves the rest open:
    `[open] Otherwise: as the operation extending it says.`

  The proof obligation stays `[extension]`: an extension keeps the
  effects it extends, and narrows what they leave open.
- I. Access as abstract operations. A domain `request` holds the
  session and Signed-in request. A domain adds its own: core's
  Association request, Member request, Manager request. Every
  operation run by `ui.md` extends one of them, or says `Public.`:
  its header names its role, and no operation can forget an access
  check.

  An abstract operation holds only decisions of the project, by the
  silver rule. What the notation means (a typed input, a refused
  case changing nothing) is stated once by Dev43, in the skill.
- J. The displays of the abstract refusals are stated once in
  `ui.md`, e.g. a refresh refused or failing.
- K. A grammar of these shapes, checked by `check.py`.

## Open points

- Tests and inherited cases (H): an abstract refusal is tested on
  each operation that extends it. `check.py` derives its path on the
  operation, e.g. `/core/operations/register/member`, for tests to
  cite.
- A case given by its tag alone (E) is not a path: `check.py` joins
  it with the operation named above.
- A definition (B): cited by tests, or by no test?
- A `###` group (F) stays out of the path: renaming a group breaks no
  citation; tags stay unique in the `##` section.
- Order between the refusals that two domains add to one operation
  under the same name (H): unstated, today as well.
- A role that depends on an input (Register: the member is the user,
  or a manager proposes) stays a case; the header gives the least
  role.
- Tests of the types (A): each type's validity is tested once,
  through one operation, not on every operation.
- Operations no request runs (triggered, migrations) extend nothing.

## Next

Done: rewrites of the densest rules of Gilda, with their findings, in
[gilda-rewrites.md](gilda-rewrites.md).

Then: choose the candidates, settle the open points, and write the
rules into the skills and `check.py`.
