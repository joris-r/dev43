# Backlog

Real-world feedback: see the
[GitHub issues](https://github.com/joris-r/dev43/issues).

## Before 5.0

### Form of the specification

- **Grammar and semantics of each document** of `docs/specification/`,
  as `ui.md`, `model.md`, `operations.md`, `migrations.md`, `api.md`,
  `outbound.md`, `security.md`, `scenarios.md`, `performance.md`,
  `technical.md`, `contents.md` and `design.md` have them, one at a time.
  [Order](#order-of-the-grammars)
- **Deletion in `operations.md`**: review it as `model.md` was. The
  model says what becomes of each field designating a deletable entity,
  the operation chooses within that.
  [Places to fix](#deletion-in-operationsmd)
- **Making an element visible**: `ui.md` has no word for it. "./content
  shows ./message" may place it or reveal it. Seen in tool-lending.
- **Reserved words**: one list, in `docs/specification/README.md`, with
  the triggers `arrival`, `start` and `every <duration>` of `ui.md`.
  Tags are never reserved.
- **`Statements:`**, a loophole: no document relies on it, each use gets
  a clause of its own, then it may go. Done in `api.md`,
  `outbound.md` and `design.md`.

### Text of the docs and the skills

- **`## Advice` for each document**, in its file of
  `skills/specification/`, as `model.md` has: move there the advice now
  mixed in `Logic` or `Constraints`. Then
  `docs/specification/README.md` no longer says "when useful".
- **General point of view** in `docs/specification/`, in place of the
  agent's, e.g. "the human cares", except where it says who does what.
  Done in `operations.md`.
- **`docs/specification/checks.md`**: re-balance and structure it, the
  `spec` and `tests` checks under one intro, in sections.
- **`When all of:`**: add it to the skeleton or the constraints of
  `skills/specification/operations.md`, which shows only `When any of:`.

### Checks

- **Soundness**: check that functions are total and well-defined.
- **`check.py` and `_design/general.md`**: check its form, as that of
  `design.md`. Today the script reads nothing in `_design/`.
- **`check.py` [migrations]**: report a migration that calls a
  definition or runs an operation.

### Example, trial and migration

- **Kanban mockups**, `docs/examples/02_kanban_web/docs/_design/`: one
  `page-board.html` with every state, in place of the v4 element
  mockups.
- **Trial of the new `ui.md` on Gilda**: is it shorter than in v4?
  [Protocol](#trial-on-gilda)
- **Migration to 5**, as steps of `dev43:migrate`, under its
  `### To 5.0`, in place of the guard that stops there.
  [Steps](#migration-to-5)

## Later

- **Agent safety**: secrets in context and commits, commands run, trust
  in added dependencies.
- **Automated review as a means of coverage**: an agent check that
  cites paths, e.g. the running software against the `_design/`
  mockups.
- **Concurrency** in the process, including the load of concurrent
  requests in `performance.md`.
- **Parts with a state of their own**: two servers, each with its
  database, whose copies may lag. Today all the parts share one state.
  With it, a send from one to the other, its answers checked against the
  call of `api.md`, as `outbound.md` had until beta 56.
- **Patterns**: the shapes of `docs/specification/patterns.md` as a
  plugin file the specification skill offers.
- **Server-rendered UI**, e.g. htmx: how `api.md` answers with HTML
  without restating `ui.md`, and whether such a page is a part.
- **Effect semantics**: study `Effect:` against B substitutions (frame,
  parallel effects, running an operation) on a case study.
- **Soundness bench**, archived: a base project and one mutant per
  check, in [soundness-bench/](soundness-bench/BACKLOG.md).

## Details

### Order of the grammars

1. `README.md`: what every document shares, tags, paths, clauses.

### Deletion in operations.md

Three places still let the operation alone say what becomes of the
field:

- `operations.md` in `docs/specification/`;
- `operations.md` in `skills/specification/`;
- `[references]` of the soundness skill.

### Trial on Gilda

- Rewrite the Occurrence menu of `docs/planning/ui.md` in v5 form, in a
  Gilda session (`/home/joris/DEV/perso/gilda/`), without committing.
- The first trial, at beta 43, took about 1,200 words against 900 in
  v4.
- Expected: shorter, the holder closing its confirmation, no event that
  only closes a dialog, and the shared `No answer:` for its repeated
  generic error.

### Migration to 5

- **Paths that move**, e.g. a threat under a `###` group: rewrite their
  citations. `check.py` reports each one left.
- **Shape `direct`** of an outline increment becomes `code-only`.
- **An operation run once on stored data**, e.g. Gilda's
  `## Migrate <x>` with `Trigger: once`, becomes a migration of
  `migrations.md`: its `Trigger:` becomes `Earlier:`, chained by
  `After:`.
- **`Extends:`**
  - For the operation of another domain with the same name, it becomes
    `Refines:`.
  - Otherwise it goes: its cases become the operation's own guards, a
    condition several share a definition of `model.md`.
  - An operation run by nothing, there only to be extended, is deleted.
    The threats citing its cases cite the case of each operation.
- **`- <case>: unspecified.`**, in partial mode, becomes a tagged
  numbered case, `When <case>: unspecified.`, with its line
  `Unspecified.` in each interface running the operation.
- **`The operations run on …`** in `technical.md` becomes `Runs on:` in
  that of each domain, each part gets its `##`, and each interface its
  `Part:`; with one part, the item goes. A path `/technical/general/<tag>` moves with its
  rule.
- **A refresh on `close of <dialog>`** in `ui.md`, after a run of the
  dialog, becomes a follow-up of its outcome.
