---
name: migrate
description: Dev43 migration of a project to the current form, from the last version of Dev43 4 or from an earlier minor version of Dev43 5. Loaded by dev43:core when the major or minor version of the project's Dev43 trailer is lower than the plugin's. Rewrites the specification and the tests' citations, without changing any decision.
---

# Migration

Load `dev43:core` first if it is not loaded.

Goal: the specification in the current form, every decision kept, and
the tests citing it. A migration changes the form, never a decision,
except the deletions the human approves. A statement the current form
requires and the old one left open states the current behavior of the
code, marked `@dev43:unsure` for the human. A line that only gives the
form (inputs, types, the state concept) needs no mark.

## Start

- The migration starts in Pause. If an increment is in progress,
  finish it under the old rules first, then migrate.
- A project on Dev43 3, or on Dev43 4 before 4.17, first updates to
  4.17 with the Dev43 4 plugin, whose `dev43:migrate` holds those
  steps.
- Propose it as one increment of shape `migrate`, whatever the size,
  with phases Specification and Tests, then Implementation only if a
  new test fails. Its gates: Specification Exploration, where the
  human rules on the decisions a step raises, and Specification
  Verification, where the human reviews the whole changed
  specification.
- The [steps](#steps) after the project's version, in order, in the
  same increment.
- On `next`, the commits of the increment record `Dev43:` the new
  plugin version.

## Steps

Each step brings `docs/` and `docs_future/` to the form of the
`dev43:specification` skill on one point. A rule the step does not
name is unchanged. Changes of the process alone (gates, the scope of
an increment, the checks) need no step. When no step applies, tell
the human what changed and record the new version in your next
commit, without an increment.

### To 5.0

Not written yet: stop, and tell the human that the migration to 5 is
not ready.

## Tests

- Existing tests change only their citations: each moved path becomes
  the paths of what the test checks.
- Each tag without a test gets one, written as in `dev43:tests`. It
  checks the current behavior, so it passes on the current code; one
  that fails is a counterexample, to raise to the human.
- Verification is that of `dev43:tests`, with one more agent check:
  - [citations] Each changed citation names what its test checks.

  [faithful], [cases] and [level] apply only to the new tests. A gap
  in the coverage of existing tests is proposed as an entry in
  `docs_future/BACKLOG.md`.

## Implementation

Only if a new test fails and the human decides the code is wrong: fix
the code, as in `dev43:implementation`.

## Exit

The final review (see `dev43:core`, Final review).
