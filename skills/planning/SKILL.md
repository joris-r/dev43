---
name: planning
description: Dev43 planning of an increment. Use when the human starts an increment, in Pause, or when the plan of the current increment no longer fits. Analyzes the potential impact of the change and proposes its plan: scope, phases and gates.
---

# Planning

Load `dev43:core` first if it is not loaded.

Goal: a plan the human approves, which spends their attention where the
change can do harm.

Planning settles the plan, not the solution, and produces no file. If
the solution needs discussing or showing first (a screen design, a
preview), plan a Specification phase with its Exploration as a gate,
and do it there.

## Open features

Each folder of `docs_future/` other than its `BACKLOG.md` is an open
feature. When the human starts an increment without naming its work,
e.g. by `next` in Pause, list the open features, each with the next
increment of its outline, and the project backlog.

An increment of a feature takes the first increment of its outline
not done, with the lessons of `docs_future/<feature>/BACKLOG.md`. If a
lesson calls the outline into question, propose a `specify-future` increment
first.

## Impact analysis

Read the relevant parts of `docs/` and `docs_future/`, the tests and
the code, and the earlier decisions on the topic
(`git log --grep=<keyword>`). Find what the change touches: statements
of behavior, the model, the domains that depend on them (their
`README.md`), stored data, tests, code, tooling; and what it could
break, open features included. A changed invariant that stored data
may break, or a changed form of stored data, needs a migration of
`migrations.md`.

A change that adds an asset, an actor, an entry point or a boundary,
or that changes the security context of `docs/README.md`, has
`security.md` in its scope, takes `full`, `specify-existing` or
`specify-future`, and has Specification Exploration as a gate,
unless the human reviewed it in `docs_future/<feature>/`. On existing
code, while `security.md` is empty, propose "write the threat model"
first when the change adds an entry point.

A change too large for one increment (a new domain, a reshaped model,
several concepts or operations) is first written ahead, in a
`specify-future` increment.

## Scope

An increment carries one small, coherent subject. The other subjects
the human brings go to `docs_future/BACKLOG.md`, as entries they
approve. A future specification may hold a large change, but each
`specify-future` increment writes one subject of it.

On the first increment of a project without source code, the scope
is a trivial feature that runs through the whole stack, such as a
hello world: the increment sets up the purpose, the stack and the
conventions. The real features go to the backlog, for the increments
that follow.

## The plan

Propose it in one message: a slug, the feature if any, the scope in
one sentence, the phases and the gates, with a few words
on why for each gate. If something in the impact cannot be settled
from the project, raise it first, one point per message.

The human approves the plan with `next`: start the first phase with its
skill.

### Phases

Start from one of the typical plans of `dev43:core`, Planning phase. To
choose:

- `code-only` covers tooling, configuration, dependencies, `CLAUDE.md`,
  a refactoring, and a small change outside the specification
  (appearance that `_design/` does not show, assets, unspecified
  wording). The existing suites must pass unmodified.
- `technical` is for a change of the `technical.md` of the root, or a
  structural one (a new framework, a new repo layout).
  An appearance change that `_design/` shows takes it too.
- When `code-only` or `technical` changes existing code, show a short
  before/after excerpt in the plan.
- `specify-existing` has no Tests phase when the change specifies no
  behavior.
- `specify-future` writes, updates or deletes
  `docs_future/<feature>/`: a new feature, an important lesson, or an
  abandoned feature. `docs/` does not change.

An increment of a feature usually takes `full`; its Specification
only applies the increment's patch, `docs_future/<feature>/<n>.patch`,
to `docs/`. An increment without a patch takes the typical plan its
outline names, and updates the feature in its first phase, as a Specification
would (see `dev43:specification`, Production).

### Gates

List the gates besides the final review. Choose them from the potential
impact of the change, not from its size:

- no specified behavior changes: none;
- behavior changes, and the human reviewed it in
  `docs_future/<feature>/`: no Specification gate;
- behavior changes, and the increment writes it: Specification
  Review;
- the change holds a decision the human may not share (a statement
  open to debate, a new concept, a choice hard to reverse):
  Specification Exploration;
- the change is what later work builds on and would be costly to redo
  (the model, the stack, a new interface): Specification Review;
- the first increment of a project: every gate, Tests and
  Implementation included. It sets up the stack, the test suites and the
  code that all later work copies.

Follow the project's `CLAUDE.md` where it says more.

## Changing the plan

When the plan no longer fits (a point the plan missed, a scope that
grows), propose a new one in the same way, and record it in the next
commit. Say also where the work goes on: the Exploration of the phase in
progress, or the same step when the work done still fits. The phases
already committed stay as they are.
