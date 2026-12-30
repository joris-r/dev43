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
  process_principles.md     context and principles, as now
  process/
    README.md               the process, its roles, the interface
    state.md                the state, as data
    transitions.md          the moves between states, in a fixed form
    engineering.md          how the specification, the tests and the
                            code are written
  specification/
    README.md               what every document shares
    <document>.md           or a folder <document>/, if it splits well
  examples/                 as now
```

### The process

- `README.md`: what the process is; the roles (human, agent, phase
  agent, orchestrator, agent check); the interface with the
  specification.
- `state.md`: the state as data, each piece with its meaning, its
  values and where it is kept: the trailers of the last commit, the
  index, the backlog, the folders of `docs_future/`.
- `transitions.md`: one section per move, e.g. start an increment, a
  step of a phase, pass a gate, return, amend, abandon, pause, a
  supervised run, the final review, open and save a patch. Each in a
  fixed form:

  ```markdown
  ## Return

  From:
  - A step of a phase, when a later step shows an earlier phase was wrong.

  To:
  - The Exploration of that phase.

  Decided by:
  - The human, for a return to Specification; an agent check, for a
    return to Tests.

  Commits:
  - The work in progress, as `[<increment>] <Phase> (wip)`.
  - Each phase done again, as `[<increment>] <Phase> (return)`.

  Enforced by:
  - git: the wip commit and its trailers. Skill: dev43:core.
  ```

  The marks, the agent checks, the gates and the final review are
  moves, or parts of moves: they are here, with the backlog and the
  future features of `docs/future.md`, which goes.
- `engineering.md`: how each artifact is written and checked, the
  specification, the tests and the code, and the good practice of the
  methods Dev43 draws on. Of the specification, only what holds for any
  language: its form is the other half.

The interface with the specification, what the process relies on:

- a folder of documents, which the human reviews;
- statements with paths;
- tests that cite those paths;
- a script that checks the form and the coverage;
- an agent check of soundness;
- a future version, written as patches of that folder.

### The specification language

One file per document, as now, each in four parts, in this order; split
into a folder of four files where it reads well:

- **Syntax**: the skeleton and the grammar, text to tree.
- **Well-formedness**: the rules a script decides on the tree, each
  naming its check, e.g. `[interfaces]`; `checks.md` is dissolved into
  the documents. Kept apart from the syntax, so that both can later
  become the model of the language and its invariants.
- **Semantics**: what each node binds, and the obligations.
- **Advice**: the examples, the wordings, what to think of.

`README.md` holds the same four parts for what every document shares:
tags, paths, clauses, domains, descriptions.

## Outline

1. Framing: this document.
2. Process, state: `docs/process/README.md` and `state.md`, from the
   principles, `skills/core` and `docs/future.md`.
3. Process, transitions: `docs/process/transitions.md`; `docs/future.md`
   goes.
4. Process, engineering: `docs/process/engineering.md`.
5. Principles: `process_principles.md` follows the two halves.
6. How to specify, shared: `docs/specification/README.md` in four parts.
7. How to specify, each document, in groups: model and operations,
   migrations; the interfaces; the other documents. `checks.md` goes
   with the last.
8. Prune: what is said twice in `docs/`.

## Lessons

Where the documentation draws away from the skills and the plugin, to
carry to them later:

- The third step of a phase is Review, formerly Verification.
- Human and agent are authors; the roles are decider, producer,
  validator, verifier and orchestrator. A phase agent is an agent
  producing, an agent check an agent validating or verifying.
- The plan is scope, phases, gates, feature and supervised; the ten
  shapes are typical plans. `Dev43-Shape` is no piece of the state.
- The phases of the plan are a sequence, not a subset in a fixed order.
  Return and Amendment are changes of the plan that are not forward,
  no longer exceptional phases; `Dev43-Phases` holds the forward list
  only. Abandon is a move to Pause.
- An abandon keeps only what Pause may change, the entries of the
  backlogs; the skills say "what the human chooses", with backlog edits
  as an example.

## Next

Pass 3, transitions, needs from pass 2:

- `docs/process/README.md` names the step Review (formerly Verification),
  and the roles decider, producer, validator, verifier, orchestrator;
  human and agent are authors, not roles.
- `docs/process/state.md` drops the shape as a piece of the state: the
  plan is scope, phases, gates, feature, supervised. The ten shapes of
  `skills/core` become typical plans, under Planning in
  `transitions.md`.
- Return and Amendment are changes of the plan, Abandon a move to Pause
  (see Lessons).
- `transitions.md` gets the change of the plan during an increment.
- Check the invariants of `state.md`, What always holds, against each
  move: every move keeps them; then remove its mark.
- The coverage becomes partial only at `dev43:init` on existing
  software, and never from complete: a rule on the moves, not an
  invariant of the state.
- Left out of `state.md`, for `transitions.md`: each message of the agent
  shows the phase and the step, `[<Phase> · <Step>]`; after a `/clear`,
  with work uncommitted, the human says the step.
