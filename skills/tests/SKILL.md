---
name: tests
description: Dev43 Tests phase of an increment. Use when the plan of the increment reaches the Tests phase. Writes tests, each citing the paths it checks in the specification, before any implementation.
---

# Tests

Load `dev43:core` first if it is not loaded.

Goal: a test suite that faithfully expresses the change of the
specification (see `dev43:core`, How to read specification). Tests are
written before the implementation and are read-only during it.

## Exploration

1. Read the change and the test clauses of `docs/technical.md`:
   `Test levels:`, `Test budget:`, `Test rules:`, `Checks:`.
2. Decide what to test, and at which of its levels. The
   specification gives the cases; choose here the values that exercise
   them, edges included.
3. Raise to the human only what the specification must settle: a
   state or an input no case settles, a statement that cannot be
   tested, a new need for the test clauses of `technical.md`. Each one is a
   change of the specification (see `dev43:core`, Late points); a
   statement accepted as not testable gets a `!` tag.

## Production

Work without interrupting.

- Each test cites, in a comment, the paths it checks. A scenario has
  one end-to-end test, citing its section path.
- Never copy specification text into tests.
- Every tag and scenario added or changed by the change has a test.
  What it establishes, by kind of statement:
  - a case: from a state meeting its condition, its result and the
    state after it. Where it changes one element of a collection, the
    test also looks at the others;
  - a case without an effect: the state unchanged, and its result if
    any;
  - a case an extension lists: run through that extension, under its
    path;
  - the initial state: what the software gives before any operation;
  - an invariant: one check of it, citing its path, run on the state
    after each operation test;
  - a definition: its value in each of its cases, by its own tests
    or by the tests of the statements that use it, which then also
    cite its path;
  - a display: what is shown in that state or after that outcome;
  - a trigger: it runs its operation, each input from its source;
  - a migration: from stored data of the earlier form, the state
    after it; one test per case of `migrations.md`, never edited once
    the migration is released.
- A statement is tested once, at the cheapest level of `Test levels:`
  that can observe it. A higher-level test of a tag checks only what the
  lower level cannot observe. The scenarios are the end-to-end tests.
- A test checks nothing the specification leaves free, unstated or
  `unspecified`: of `an id no card has`, only that no other card has
  it.
- A test reaches its starting state through operations, from the
  initial state. It writes stored data directly only for a migration.
- Update or delete the existing tests that check something the change
  modifies or removes; find them by the paths they cite, by the entry
  points whose behavior changes (e.g. a command, a route), and by the
  text whose display changes, in each language, with the helpers that
  build it.
- New tests fail for the right reason before implementation (missing
  behavior, not syntax or setup errors). Run them alone to confirm,
  not the whole suite. On a
  return from Implementation, this applies only to new or changed
  tests, and the wip code is in place: one may already pass because
  of it; name it in your hand-over.
- A new test that already passes is not vacuous (e.g. a loop over
  elements that do not exist yet): it is a negative check, or behavior
  the existing code already meets. Name each in your hand-over and say
  why it passes.
- In an increment without an Implementation phase (`clarify`,
  `specify-existing`, `tests-only`), instead of the two points above:
  every new test passes on the current code. A test that fails reveals
  a counterexample: tell the human. On a bug, the statement, if the
  change adds it, leaves the change, its test is deleted, and you propose an entry in
  `docs_future/BACKLOG.md` to fix it.
- Write only the minimum non-test code the tests need to compile
  (stubs, signatures); mark it if it fixes an interface, or adds a
  dependency or service the specification does not name. If the project
  has no code yet, also set up the project and the test tooling, as
  `docs/technical.md` says.

Mark the choices you are unsure of. Run the checks, agent checks
included, and fix what fails. Then make the exit commit; in the last
phase, hand over for the final review instead.

## Checks

Script: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py" tests`.

- [coverage] Every tag without `!` and every scenario has a test, and
  no test cites a tag with `!`; an `unspecified` case, and the line
  of an interface answering it, have no test; a threat a scenario plays is covered
  by the test of that scenario; every test path resolves. Every test
  file, verifier included, has `test` in its path, where the check
  reads it.

Run:

- The new tests fail for the right reason, or already pass and are
  named in the hand-over. In an increment without an
  Implementation phase, instead: the Full check of `docs/technical.md` passes, and
  each suite stays within its `Test budget:`.

Agent checks, in a fresh context (see `dev43:core`, Agent checks), on
the tests added or changed by the increment:

- [faithful] Each new or changed test checks what its statement says,
  and nothing the specification leaves free or unstated.
- [cases] The test cases of each added or changed tag cover what it
  says.
- [level] Each new or changed test adds something to the lower-level
  tests of its tag: flag one that repeats what they establish.

## Exit

Checks pass and no marks remain, but those of late points (see
`dev43:core`, Late points). Next phase: the next one of the plan.
In the last phase, the human approves at the final review (see
`dev43:core`, Final review); Next is `Pause`.
From now on, tests are read-only.

Commit as `[<increment>] Tests` (see `dev43:core`, Git).
