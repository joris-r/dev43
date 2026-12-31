# Reorganise the documentation

The documentation of Dev43, in `docs/`, becomes two halves, each
independent of the other:

- **The process**: how the work is organised, and how it is conducted.
  The state, the moves between states, who decides each, and what enforces
  it; how the specification, the tests and the code are written.
- **The specification language**: how to specify. The form of the
  documents, what a script decides on them, what they mean, and advice.

The process could stay the same under another specification language, and
the reverse. What the process needs from a specification is written once,
as the interface between the two.

Only the documentation changes. The skills are instructions for the agents,
organised by what an agent needs, so they mix both halves: they stay as
they are. `check.py` stays as it is too; its split is in the
[backlog](../BACKLOG.md).

## Target

```
docs/
  README.md                 the entry: goal, two rules, rationale,
                            principles
  process/
    README.md               the process, its roles, the interface
    state.md                the state, as data
    transitions.md          the moves between states, in a fixed form
    engineering.md          how the specification, the tests and the
                            code are written
  specification/
    README.md               what every document shares
    interfaces.md           what ui.md, api.md and outbound.md share
    <document>.md           or a folder <document>/, if it splits well
  examples/                 as now
```

### The process

- `README.md`: what the process is; the roles, the agents and
  their two modes; the interface with the
  specification.
- `state.md`: the state as data, each piece with its meaning, its
  values and where it is kept: the trailers of the last commit, the
  index, the backlog, the folders of `docs_future/`.
- `transitions.md`: one section per move, e.g. start an increment, a
  step of a phase, pass a gate, return, amend, abandon, pause, a
  supervised run, the final review, open and save a patch. Each in a
  fixed form:

  ```markdown
  ### End Exploration

  Guard:
  - The step is Exploration, with no point open.

  Input:
  - At a gate, from the human: `next`.

  Effect:
  - The step is Production.
  ```

  and `Output:`, what is shown to the human. A move is atomic: a wait in the
  middle makes two moves. What enforces them is said once,
  before the moves.

  The marks, the agent checks, the gates and the final review are
  moves, or parts of moves: they are here, with the backlog and the
  future features of `docs/future.md`, which goes.
- `engineering.md`: how each artifact is written, verified and validated, the
  specification, the tests and the code. Only what would survive a
  change of the specification language: the rest is the other half.

The interface with the specification, what the process relies on:

- a folder of documents, which the human reviews;
- statements with paths;
- tests that cite those paths;
- the test levels, and the budget of each suite;
- a threat model: what to protect, and from whom;
- a script that checks the form and the coverage;
- an agent check of soundness;
- a future version, written as patches of that folder.

### The specification language

One file per document, as now, each in four parts, in this order; split
into a folder of four files where it reads well:

- **Syntax**: the skeleton and the grammar, text to tree.
- **Well-formedness**: the rules a script can decide on the trees, each
  under the name of its check, e.g. `[interfaces]`, or `[unchecked]` when
  `check.py` does not check it yet; `checks.md` is dissolved into
  the documents. Kept apart from the syntax, so that both can later
  become the model of the language and its invariants.
- **Semantics**: what each node binds, and the obligations: the conditions
  that need the meaning, so that an agent or the human judges them.
- **Advice**: the examples, the wordings, what to think of.

`README.md` holds the same four parts for what every document shares:
tags, paths, clauses, domains, descriptions.

## Outline

1. Framing: this document.
2. Process, state: `docs/process/README.md` and `state.md`, from the
   principles, `skills/core` and `docs/future.md`.
3. Process, transitions: `docs/process/transitions.md`; `docs/future.md`
   goes, its layout to `state.md`.
4. Process, engineering: `docs/process/engineering.md`.
5. Principles: `docs/README.md` replaces `process_principles.md`, whose
   reasons go next to what they explain.
6. How to specify, shared: `docs/specification/README.md` in four parts.
7. How to specify, each document, in groups: model and operations,
   migrations; the interfaces; the other documents. `checks.md` goes
   with the last.
8. Prune: what is said twice in `docs/`.

## Lessons

Where the documentation draws away from the skills and the plugin, to
carry to them later:

- The third step of a phase is Review, formerly Verification.
- The roles are specifier, tester, implementer and reviewer, independent of
  each other. The orchestrator is no role: it is the agent of the session in
  the supervised mode, as opposed to the direct one. "Phase agent" goes: it
  is the tester or the implementer.
- The plan is scope, phases, gates, feature and supervised; the ten
  shapes are typical plans. `Dev43-Shape` is no piece of the state.
- The phases of the plan are a sequence, not a subset in a fixed order.
  Return and Amendment are changes of the plan that are not forward,
  no longer exceptional phases; `Dev43-Phases` holds the forward list
  only. Abandon is a move to Pause.
- An abandon keeps only what Pause may change, the entries of the
  backlogs; the skills say "what the human chooses", with backlog edits
  as an example.
- Stopping a supervised run within an increment keeps `Dev43-Feature`
  until that increment ends; the skills drop it at once.
- A small late point found in Tests, with its one or two tests, joins the
  phase and makes its Review a gate; the skills only give the amendment,
  for Implementation.
- A plan proposed during an increment names the step where the work goes
  on: the Exploration of the phase, or the same step when the work still
  fits; the skills say nothing of it.
- The index belongs to the human only while they review; elsewhere the
  agent stages freely. The skills give it to the human at all times.
- The methods named in Main principles of `core` (V-model, TDD, BDD, B
  method) only frame the agent: a writing trick, not rules. What Dev43 takes
  from them is already in its rules.
- The golden and the silver rules say only who decides, each on its own; what
  the specification records follows from them. In `core`, the golden rule also
  says what is written.
- A definition may call itself, on strictly smaller arguments: a new
  obligation, for the skills `specification` and `soundness`. An invariant it
  relies on does not call it.
- An entity given to a definition comes with its fields, as they are where the
  call is read: the skills do not say it.
- `Statements:`, the last clause of any section, takes what has its place in
  no clause; the skill `specification` says the nearest clause, with a mark.
  To carry to `check.py`, which refuses it, to the tests that verify so, and
  to the skill `migrate`, where `Statements:` goes.
- `/specification/unchecked` lists the rules that `check.py` could check;
  `operations.md` adds one.
- An invariant of a type calls no definition that takes or returns a value of
  that type: a new obligation, for the skills `specification` and `soundness`.
- A type may use itself, its values being built in a finite number of steps:
  the skills do not say it.
- The name of a check or of an obligation is defined once, in brackets, and
  cited elsewhere by its path, e.g. `/specification/model/references`. The
  skills and the output of `check.py` keep `[name]`. The skill `soundness` has
  [well-defined] for what is now [pure], [total] and [well-defined], and
  lacks [well-founded].
- What a test establishes for the interfaces goes further than the skill
  `tests`: the answers, refusals and `Format:` of `api.md`, the requests,
  answers and `cached` of `outbound.md`, and a default tested once in all three.

## Next

Pass 7, how to specify, each document, in three groups, one session each. The
first two are done: `model.md`, `operations.md` and `migrations.md`; then
`interfaces.md`, `ui.md`, `api.md` and `outbound.md`. Left are the others:
`protocols.md`, `contents.md`, `design.md`, `scenarios.md`, `technical.md`,
`security.md` and `performance.md`. `checks.md` is then left with the features
and the tests.

- To read: `docs/specification/README.md`, whose four parts are the model to
  follow; the documents of the group, and their sections of `checks.md`. Of
  `docs/process/`, only `engineering.md`: what is said there is not said again.
- A mark is a notion of the process: the specification language says that the
  human is asked or told.
- `operations.md` is an example of the four parts. Semantics ends with
  Obligations, each under its name in the skill `soundness`, then
  `### What a test establishes`, one item per kind of statement.
- A name is defined once, in brackets, and cited elsewhere by its path:
  `/specification/<file>/<name>`, `/specification/<name>` for the README,
  `/process/engineering/<name>`. A document that adds conditions to a check of
  the README says "`/specification/<name>` also requires:". So [form] and
  [documents], which `checks.md` repeats, are not defined again.
- `part-path` stays in the grammar of `technical.md`: `interfaces.md` and
  `operations.md` use it. Its tables become lists.
- `ui.md` links to `technical.md#channels`, and `technical.md` to
  `ui.md#an-answer-that-comes-with-another`.
- `technical.md` takes a sentence that left `operations.md`: review checks that
  the operations are atomic, unless a test level covers it.
- [checks.md](checks.md) is out of `docs/`: a list of all the checks is for the
  work on the script. What is left of it after the documents, i.e. its
  introduction, the features and the tests, goes to the split of `check.py`,
  in the [backlog](../BACKLOG.md).

The semantics of each document take what `engineering.md` leaves out, as it
depends on the specification language:

- what a test establishes for each kind of statement: skill `tests`,
  Production;
- what [soundness] establishes: skill `soundness`;
- the checks of the code: [protocols], [texts], [look], and the part of
  [technical] on `!` rules: skill `implementation`, Verification;
- `Test levels:`, `Test budget:`, `Test rules:` and `Checks:`, in
  `technical.md`.
