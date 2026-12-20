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
- v5: the migration to 5, as steps of `dev43:migrate`:
  - paths that move, e.g. a threat under a `###` group: rewrite their
    citations; `check.py` reports each one left;
  - an outline increment of shape `direct` becomes `code-only`;
  - an operation run once on stored data, e.g. Gilda's `## Migrate
    <x>` with `Trigger: once`, becomes a migration of `migrations.md`:
    its `Trigger:` becomes `Earlier:`, chained by `After:`;
  - in partial mode, a v4 line `- <case>: unspecified.` becomes a
    tagged numbered case, `When <case>: unspecified.`, with its line
    `Unspecified.` in each interface running the operation.
- Patterns: the shapes of `docs/specification/patterns.md` as a
  plugin file the specification skill offers.
- Specification skill split: one skill per document or group of
  documents, loaded when the change touches it; skill text optimized
  for the agent, the extra explanation in `docs/specification/`.
- v5: late points and writing rules. An agent in Tests or
  Implementation that adds a line to the specification (late point,
  Amendment) has only the reading rules of core: the writing rules are
  in the specification skill, too long to load for one line. The split
  above may solve it.
- A server-rendered UI, e.g. htmx: how `api.md` answers with HTML
  without restating `ui.md`.
- Effect semantics: study `Effect:` against B substitutions (frame,
  parallel effects, running an operation) on a case study.
- v5: no hardcoded tags. The reserved tags (`no-answer`,
  `invalid-<input>`, `request`, `failed`) are fixed by the form; find
  a form where the project names them.
- v5: one list of every reserved tag and word, in
  `docs/specification/README.md`: today the tags `invalid-<input>`
  and `no-answer` and the triggers `arrival`, `start` and
  `every <duration>` in `ui.md`, the tags `request` and `failed` in
  `outbound.md`.
- v5: migration cite definition, they can change over time
- v5: `docs/examples/02_kanban_web/docs/_design/`: one
  `page-board.html` with every state, in place of the v4 element
  mockups.
