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

The documentation changes first, then its lessons go to the skills and to
`check.py`. The skills are instructions for the agents, organised by what an
agent needs, so they keep mixing both halves. The split of `check.py` is in
the [backlog](../BACKLOG.md).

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
9. Skills, process: `core`, `planning`, `supervise`, and the names of the
   steps, roles and plans in the others.
10. `check.py` and its tests: `Statements:` accepted, and the rules of
    `/specification/unchecked` that are cheap to check.
11. Skills, specification language: `specification` and `soundness`, with the
    checks of `tests` and `implementation`.
12. `migrate`: what a project in the form of 5.0 has to change.

## Lessons

Where the documentation draws away from the skills and the plugin, to
carry to them later:

- A definition may call itself, on strictly smaller arguments: a new
  obligation, for the skills `specification` and `soundness`. An invariant it
  relies on does not call it.
- An entity given to a definition comes with its fields, as they are where the
  call is read: the skills do not say it.
- `Statements:`, the last clause of any section, takes what has its place in
  no clause; the skill `specification` says the nearest clause, with a mark.
  To carry to the skill `specification`, where the agent also tells the human
  of each one, as the script prints nothing, and to the skill `migrate`, where
  `Statements:` goes.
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
- The skill `implementation` has [protocols] for what is now [protocol-code],
  the name being the one of a script check. The skill `soundness` has
  [contents] for what is now [text-cited], [text-truth] and [text-values].
- The operations are atomic as `technical.md` says: a check of the code, for
  the skill `implementation`.

## Next

Pass 10 is done: `check.py` accepts `Statements:` and checks most of what was
`[unchecked]`. Next, pass 11, the skills `specification` and `soundness`, with
the checks of `tests` and `implementation`.

For pass 11:

- What the specification does not say is described in
  `docs/process/engineering.md`; `docs/specification/README.md` only names it.
- A call made again after no answer is in `interfaces.md`, `[again]`; the
  skills may still have it under the operations.
- In each document, the notes under the skeleton say only what the skeleton,
  the grammar and Well-formedness do not.
- [checks.md](checks.md) keeps the checks of the features and of the tests, for
  the split of `check.py`, in the [backlog](../BACKLOG.md).

For pass 12, what a project that passes today may have to add or change, as
`check.py` now reports it:

- each domain declared at the top level, and `Non-goals:` there;
- `Documents:` and `Sections:` complete, and a `README.md` in each folder of
  one kind;
- `Initial state:` in the `operations.md` of a domain with a state;
- `Full`, `Impacted` and `Release` as the only items of `Checks:`, and a tag on
  each of `Channels:`;
- several items of `Invalid:` numbered, in `api.md` and `ui.md`;
- no `Failure:` under a run without a fetch, in `ui.md`;
- the clauses of `performance.md`, and the names of the mockups;
- the rarer ones, which the findings explain: `With:`, `Answers:` of a fetch,
  `Route:`, `Given:`, `raises`, the asset `None`, a ruling citing a definition.
