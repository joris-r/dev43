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
- Structured specification, a possible Dev43 5: a visual structure
  for human reading
  ([v5-structured-spec/](v5-structured-spec/README.md)).
- Patterns: the shapes of `docs/specification/patterns.md` as a
  plugin file the specification skill offers.
- Specification skill split: one skill per document or group of
  documents, loaded when the change touches it; skill text optimized
  for the agent, the extra explanation in `docs/specification/`.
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
- v5: a definition declares its arguments in a syntax of their own,
  each named and typed; today they are read from the prose after its
  name, e.g. "the **managed association** of a slug for a visitor at
  a time `t`" (tool-lending).
- v5: migration cite definition, they can change over time
- v5: `docs/examples/02_kanban_web/docs/_design/`: one
  `page-board.html` with every state, in place of the v4 element
  mockups.
- v5: settle the open findings of the shipping trial
  ([shipping/](v5-structured-spec/shipping/README.md)).
