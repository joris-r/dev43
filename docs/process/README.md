# The process

Dev43 organises the work on a software into increments, carried out by humans
and LLM agents. This folder describes the process;
[the specification](../specification/README.md) describes how to specify. The
goal of Dev43, its two rules and its principles are in the entry page,
`docs/README.md`.

Taken as given: a human, an agent, the software, its specification, its
tests and its code, and a git repository holding them.

## Drawn from the V-cycle

Dev43 keeps the part of the V-cycle that goes from the specification down
to the code, with the tests that face each level: the tests are written
from the specification before the code is written to pass them.

It leaves out the two ends of the V that face the user: capturing their
needs comes before, and the validation with the user after. All tests
are automatic: none is run by hand.

The increments are short and many, far more than in the historic
understanding of the V-cycle: agents write fast, so a cycle takes hours,
not months, and the V is run again for each small change.

## The increment

An increment carries one coherent change, small enough for a human to review
properly and for an agent to hold in its context. It starts with **Planning**,
which decides its plan: its scope, the phases it goes through, and its
gates. Then it goes through those phases, in order, each producing one
artifact:

1. **Specification**: the change of the specification.
2. **Tests**: the tests that express it.
3. **Implementation**: the code that makes them pass.

Not every increment needs the three: a refactoring needs no new tests, a
tooling update no specification. Any step may challenge the plan, and it
changes when it no longer fits. Between two increments, the process is in
**Pause**.

## The steps of a phase

Each phase but Planning goes through three steps:

1. **Exploration**: the open points of the phase are settled, with the
   human where they matter.
2. **Production**: the artifact is written without interruption; each
   choice in doubt carries a mark.
3. **Review** (formerly Verification; the skills still say so): the
   artifact is validated and verified, and the marks are ruled on.

The steps regulate how the human and the agent work together: what matters is
discussed first, then the agent works alone, and its marks keep the human aware
of what it chose.

Review is V&V:

- **validation**: the artifact is the right one, against the intent:
  the human's needs, or the artifact above;
- **verification**: the artifact is made right, against the rules: its
  form, its coverage, its consistency.

Either may be done by a human or an agent, and a script does what needs no
judgment. Each covers what the one before cannot: the script the form, the
agent the meaning, the human the decisions, so that their attention goes only
there. Mostly, the human validates
the specification, and agents do the rest:

- **Specification**
  - validation: the human, against their needs;
  - verification: the script, and the soundness check.
- **Tests**
  - validation: an agent, that each test checks what its path says;
  - verification: the script, for the coverage, the tests run, and an
    agent, for what the run does not show.
- **Implementation**
  - validation: an agent, that each statement is implemented in
    general, and no behavior added;
  - verification: the tests pass, and an agent, for the technical
    decisions and the security.

The increment ends with the **final review**, the validation of the whole
by the human: they try the software and rule on what the increment
taught. Most of what it raises becomes entries of the backlog; a
rejection is a return.

## Roles

Four roles, each held by a human or an agent:

- **Specifier**: writes the specification, from the needs of the human.
- **Tester**: writes the tests, from the specification.
- **Implementer**: writes the code, from the specification and the tests.
- **Reviewer**: validates and verifies an artifact.

What matters is their independence: each works from the artifacts, not
from the reasoning of the one who wrote them, so that an error of one is
not repeated by the next. An agent gets this independence from a fresh
context.

A small addition is the exception, as a
[late point](transitions.md#add-a-late-point) or an
[amendment](transitions.md#amend): the tester or the implementer writes
it, and the human rules on it.

## Agents

Different roles go to different agents, each with its own context: this
is what makes them independent. Two modes share the work out:

- **Direct**: one increment, driven by the human. The agent of the
  session is the specifier: it discusses with the human and writes the
  specification. Then it starts a sub-agent for each other role, and
  relays their exchanges with the human. The session ends with the
  increment: `/clear` before the next one.
- **Supervised**: several increments, the outline of a feature that the
  human approved. The agent of the session is the **orchestrator**: it
  holds none of the roles, starts a sub-agent for each, and decides in
  place of the human. It escalates only to change a decision the human
  approved. The human reviews the run at its end.

## The documents

- [state.md](state.md): the state of the process, as data, and where
  it is kept.
- [transitions.md](transitions.md): the moves between states, each with its
  guard, its input, its effect and its output.
- [engineering.md](engineering.md): how the specification, the tests and
  the code are written, verified and validated.
