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

1. Read the change and the test clauses of the `technical.md` of the root:
   `Test levels:`, `Test budget:`, `Test rules:`, `Checks:`.
2. Decide what to test, and at which of its levels. The
   specification gives the cases; choose here the values that exercise
   them, edges included.
3. Raise to the human only what the specification must settle: a
   vague effect or result, a statement that cannot be
   tested, a new need for the test clauses of `technical.md`. Each one is a
   change of the specification (see `dev43:core`, Late points); a
   statement accepted as not testable gets a `!` tag.

## Production

Work without interrupting.

- Each test cites, in a comment, the paths it checks. A scenario has
  one end-to-end test, citing its section path.
- A comment that only explains a setup cites the section of the rule,
  e.g. `/technical/server`, never the rule: citing it says that a test
  checks it.
- Never copy specification text into tests.
- Every tag, event and scenario the change adds or changes has a test.
  What it establishes, by kind of statement:
  - a case: from a state meeting its condition, its result and the
    state after it. Where it changes one element of a collection, the
    test also looks at the others;
  - a case without an effect: the state unchanged, and its result if
    any;
  - a case a refinement lists: its own path, with what the refinement
    adds or narrows; this also covers the case it cites;
  - the initial state: what the software gives before any operation;
  - an invariant: one check of it, citing its path, run on the state
    after each operation test;
  - a definition: its value in each of its cases, by its own tests
    or by the tests of the statements that use it, which then also
    cite its path;
  - a display: what is shown in that state or after that outcome;
  - a trigger: it makes its call or runs its operation, each input from its
    source;
  - an outcome: what it changes on screen, and what must not change;
  - an answer of `api.md`, `Failure:` and `Invalid:` included: the call as it
    is sent, and the answer as it is received, written as `Format:` says.
    After a refusal or a failed fetch, the state is unchanged too;
  - a tagged item of `Format:`: a value read or written so, in one call;
  - a request of `outbound.md`: after the case, or for the fetch, what
    leaves, to whom, with which values;
  - an answer or a failure of `outbound.md`, given by a stand-in for what is
    called: what the software does on it; for a fetch, the value the
    operation gets, or that it does not run. `cached`: a second fetch in that
    time sends no request;
  - a default of an interface: once, since it does the same wherever it
    applies. What replaces it has its own test;
  - no answer: the answer lost once the operation has run;
  - a tagged break of `protocols.md`: the test makes it happen, and checks
    what follows;
  - a response time: the median of its heaviest request, repeated, on data
    seeded to the sizes, while the level produces `Load:` if there is one;
    one test per page and call it holds for. The level checks, before timing,
    that the data reaches each size;
  - a migration: from stored data of the earlier form, the state
    after it, before any later migration runs; one test per case of
    `migrations.md`, never edited once the migration is released.
- A statement is tested once, at the cheapest level of `Test levels:`
  that can observe it. A higher-level test of a tag checks only what the
  lower level cannot observe. The scenarios are the end-to-end tests.
- A test checks nothing the specification leaves open, unstated or
  `unspecified`: of `an id no card has`, only that no other card has
  it.
- A test reaches its starting state through operations, from the
  initial state. It writes stored data directly only for a migration, or
  to seed the sizes of `performance.md`, in a state that meets the
  invariants.
- Update or delete the existing tests that check something the change
  modifies or removes; find them by the paths they cite, by the entry
  points whose behavior changes (e.g. a command, a route), and by the
  text whose display changes, in each language, with the helpers that
  build it.
- New tests fail for the right reason before implementation (missing
  behavior, not syntax or setup errors). Run them alone to confirm,
  not the whole suite. On a return from Implementation, this applies
  only to new or changed tests, and the wip code is in place: one may
  already pass because of it.
- A new test that already passes is not vacuous (e.g. a loop over
  elements that do not exist yet): it is a negative check, or behavior
  the existing code, wip code included, already meets. List each, with
  why it passes, for the agent checks and in the exit commit body.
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
  the `technical.md` of the root says.
- Every test file, verifier included, has `test` in its path: the
  script reads only those.

## Review

In this order, fixing what fails before the next:

1. The script: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py" tests`.
2. The run: the new tests fail for the right reason, or already pass
   and are listed. In an increment without an Implementation phase,
   instead: the Full check of the `technical.md` of the root passes, and each
   suite stays within its `Test budget:`.
3. The agent checks, in a fresh context (see `dev43:core`, Agent
   checks), on the tests added or changed by the increment. Give them
   also the list of the tests that already pass.
   - [faithful] Each new or changed test checks what its statement
     says, and nothing the specification leaves free or unstated.
   - [cases] The test cases of each added or changed tag cover what it
     says.
   - [level] Each new or changed test adds something to the
     lower-level tests of its tag: flag one that repeats what they
     establish.
   - [passing] Each new test that already passes is a negative check,
     or behavior the code already meets, not a vacuous one.
   - [failing] Each new or changed test that fails would pass, on every
     assertion, with the code the specification asks for: walk through
     those after the first failure, which no run has reached. Flag one
     too strict for that code, e.g. a whole answer compared with one
     item, a locator that also matches a hidden copy.

## Exit

The exit commit, `[<increment>] Tests`, or the final review in the
last phase (see `dev43:core`, Commits and Final review).
