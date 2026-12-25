# Backlog

## Real-world feedback

See also https://github.com/joris-r/dev43/issues

- Nothing to report

## Features

- Agent safety: secrets in context and commits, commands run, trust
  in added dependencies.
- Automated review as a means of coverage: an agent check that cites
  paths, e.g. the running software against the `_design/` mockups.
- take the concurrency subject into account in the process,
  including the load of concurrent requests in `performance.md`
- v5: the migration to 5, as steps of `dev43:migrate`, under its
  `### To 5.0`, in place of the guard that stops there:
  - paths that move, e.g. a threat under a `###` group: rewrite their
    citations; `check.py` reports each one left;
  - an outline increment of shape `direct` becomes `code-only`;
  - an operation run once on stored data, e.g. Gilda's `## Migrate
    <x>` with `Trigger: once`, becomes a migration of `migrations.md`:
    its `Trigger:` becomes `Earlier:`, chained by `After:`;
  - `Extends:` becomes `Refines:` for the operation of another domain
    with the same name. Otherwise it goes: its cases become the
    operation's own guards, a condition several share a definition of
    `model.md`; an operation run by nothing, there only to be extended,
    is deleted, and the threats citing its cases cite the case of each
    operation;
  - in partial mode, a v4 line `- <case>: unspecified.` becomes a
    tagged numbered case, `When <case>: unspecified.`, with its line
    `Unspecified.` in each interface running the operation;
  - in `ui.md`, a refresh on `close of <dialog>` after a run of the
    dialog becomes a follow-up of its outcome.
- Patterns: the shapes of `docs/specification/patterns.md` as a
  plugin file the specification skill offers.
- A server-rendered UI, e.g. htmx: how `api.md` answers with HTML
  without restating `ui.md`.
- Effect semantics: study `Effect:` against B substitutions (frame,
  parallel effects, running an operation) on a case study.
- v5: one list of the reserved words, in
  `docs/specification/README.md`: the triggers `arrival`, `start` and
  `every <duration>` in `ui.md`. Tags are never reserved.
- v5: `docs/specification/checks.md`: re-balance and structure it,
  the `spec` and `tests` checks under one intro, in sections.
- v5: `skills/specification/operations.md` shows only `When any of:`;
  add `When all of:` to its skeleton or its constraints.
- v5: `ui.md` has no word for making an element visible: "./content
  shows ./message" may place it or reveal it. Seen in tool-lending.
- v5: trial of the new `ui.md` on Gilda
  (`/home/joris/DEV/perso/gilda/`): rewrite the Occurrence menu of
  `docs/planning/ui.md` in v5 form, in a Gilda session, without
  committing. The first trial, at beta 43, took about 1,200 words
  against 900 in v4. Expected: shorter, the holder closing its
  confirmation, no event that only closes a dialog, and the shared
  `No answer:` for its repeated generic error.
- v5: a grammar and a semantics for each document of
  `docs/specification/`, as `ui.md` and `model.md` have them, one at a
  time, in this order:
  - `operations.md`, then `migrations.md`, on the model's semantics;
  - `api.md`, then `outbound.md`, on the semantics of `ui.md`;
  - `security.md`, `scenarios.md`, `performance.md`, `technical.md`;
  - `contents.md`, `design.md`;
  - `README.md`: what every document shares, tags, paths, clauses.
- v5: interfaces: say what `api.md` and `ui.md` answer when the values
  are outside all the guards of an operation. Such a call has no tag,
  and the interfaces have one line per case. In `ui.md`, `No answer:`
  could cover it, but would mix it with a network failure.
- v5: review `operations.md` as `model.md` was: the model says what
  becomes of each field designating a deletable entity, and the
  operation chooses within that. Three places still let the operation
  alone say it: the doc and the skill of `operations.md`, and
  `[references]` of the soundness skill.
- v5: an `## Advice` section in the file of each document in
  `skills/specification/`, as `model.md` has: the advice now mixed in
  its `Logic` or its `Constraints` moves there. Then
  `docs/specification/README.md` no longer says "when useful".
- v5: `docs/specification/`: a general point of view, in place of the
  agent's, e.g. "the human cares", but where it says who does what.
  Done in `operations.md`.
- Soundness bench, archived: a base project and one mutant per
  check, in [soundness-bench/](soundness-bench/BACKLOG.md).
- v5: `check.py` [migrations] reports a migration that calls a
  definition or runs an operation.
- v5: `docs/examples/02_kanban_web/docs/_design/`: one
  `page-board.html` with every state, in place of the v4 element
  mockups.
- soudness: check if function are total and well-defined