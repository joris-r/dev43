# Structured specification

Exploratory draft, a possible Dev43 5.

Document structure: [today](layout-v4.md),
[as envisioned](layout-v5.md).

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
- Operations are separate from interfaces, as in
  [layout-v5.md](layout-v5.md). It is a change of its own, ahead of
  the candidates.
- The language stays prose: no formal notation, no executable
  specification.
- More lines for the same words is not a cost.
- H and I are adopted: extension is the one relation between
  operations, and access is a chain of abstract operations.
- A is adopted, without naming a framework: Dev43 states the meaning
  of a typed input and of an entity given by its id.
- D is adopted, in one form: `<word>`.
- C and G are adopted, as one rule: the kind of list says whether
  order matters.
- K is adopted as structural checks, not a grammar.
- B, E, F and J are adopted as they are.

## Candidates

Layout:

- A. Types carry their validity and normalization. An input
  declaring a type means, by Dev43, that a value not of that type is
  refused: the project states what each type accepts, never the
  refusal. An input whose type is an entity of the model is given by
  its id: any id is of the type, and one naming nothing is refused by
  a case of the operation, which the operation must have. Dev43
  states both, the project only what its types accept and how an
  input is normalized.
- B. Definitions are named, citable items: member name, variant,
  obsolete, registration count. An operation may have definitions
  of its own, for a value its cases compute and its statements use.
- C. One clause per line: a condition, then its outcome. A compound
  condition becomes a list, in one of three shapes:
  - "any of:";
  - "all of:";
  - "the first that holds:", numbered, as G says.

  An exception gets its own line. An example follows the rules it
  illustrates.
- D. Named placeholders for a value a rule speaks of more than once,
  always `<word>`: in backticks alone, inside the quotes in a
  displayed text. The statement using one says what it stands for,
  before or after it: "a member gets the member name `<name>`",
  "`<name>` as stored".
- E. Lists where items share a shape: the operation named once
  ("runs X, by its case:"), then one item per case,
  `[<tag>:<case>]` followed by what it shows:
  - `<tag>` is the statement's tag, its path the section's;
  - `<case>` is a case of the operation, its own or inherited, or a
    keyword: `success`, every case that does not refuse; `refused`,
    every refusal not listed;
  - an inherited refusal left out takes its display from J.
- F. `###` groups in a section, in place of a prefix every rule
  repeats; the path stays file, `##` section, tag.
- G. The kind of list says whether order matters:
  - numbered, an order: of display ("top to bottom"), of evaluation
    ("the first that holds", cases where the first that applies
    wins), of sorting ("sorted by, in turn");
  - bulleted, no order: rules, cases where exactly one applies,
    "any of", "all of".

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
  `ui.md`, for an action and for a refresh; they count as displays
  of every operation that inherits them.
- K. Structural checks of these shapes by `check.py`, only what a
  script can check without guessing:
  - an operation's header: `Abstract.`, `Extends <path>.` to an
    operation, or `Public.`;
  - an abstract operation ends with `[open] Otherwise: …`, and
    `ui.md` runs none;
  - every operation `ui.md` or `api.md` runs extends an abstract
    one or says `Public.`;
  - in `[<tag>:<case>]`, `<case>` is a case of the operation named
    above it, or `success` or `refused`;
  - a list "the first that holds:" or "in turn:" is numbered;
  - a `<word>` outside backticks and quotes is an error.

  One clause per line, no rule among contents, a placeholder saying
  what it stands for: checked by the author and the soundness agent.

## Settled points

- an inherited case (H) is tested on each operation that
  extends it. `check.py` derives its path from the extending
  operation's path and the inherited tag, e.g.
  `/planning/operations/register/member`, and coverage requires a
  test for it. An operation's own tag the same as one it inherits
  along its chain is an error.
- in `[<tag>:<case>]` (E), only `<tag>` makes a path;
  `check.py` joins `<case>` with the operation named above, to check
  it resolves.
- a definition (B) is cited by tests like any tagged
  statement, through the statements that use it; its cases are
  covered by them.
- a `###` group (F) stays out of the path, so renaming or
  moving one breaks no citation; tags stay unique in the `##`
  section, groups included.
- the order of cases follows the chain (H): those of the
  extended operation first, then those of its extension. Between two
  extensions from domains that do not depend on each other, it is
  left free, by Dev43: a test meeting both accepts either refusal. A
  project that cares makes one domain depend on the other.
- a role that depends on an input (Register: the member is
  the user, or a manager proposes) stays a case, first among the
  operation's own cases; the header gives the least role. The header
  guarantees the least role; the stronger one is a case, tested and
  checked for soundness like any other.
- a type's validity (A) is tested once, through one
  operation. The code check confirms that each input is declared
  with its type in the code.
- an operation run by the system, a migration included, extends no
  abstract operation of access; an extension under its own name is
  run with it.

## Next

Done: rewrites of the densest rules of Gilda, with their findings, in
[gilda-rewrites.md](gilda-rewrites.md).

Done: the candidates chosen, the open points settled.

Done: Minikan's specification rewritten by hand with the
candidates, in [trial/](trial/README.md), before operations were
separated from interfaces. The candidates await a ruling on its
findings.

Done: the document structure [as envisioned](layout-v5.md), with its
open points.

Then: Minikan rewritten with the separation alone, then with the
candidates, each judged on its own.

Then, if convinced: the rules in the skills and `check.py` on a
branch, and one small increment on a clone of Minikan.
