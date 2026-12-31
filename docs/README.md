# Dev43

Dev43 is a methodology to develop software with human and LLM agents. It
combines specification driven development and test driven development: the
specification is written first, the tests from it, then the code.

Its goal is that the needs of the user are correctly identified, and fulfilled
by the software. Speed of production comes after, and the freedom of the
agents is limited on purpose.

## Who decides

- **The golden rule**: humans make every decision that matters, by its
  importance or its impact.
- **The silver rule**: agents decide alone what does not matter to the human.

So the specification records a decision when it matters and a competent agent
could have chosen otherwise. What such an agent would infer is not written.

Together, they keep the human in the loop, and only on what matters.

## Why

LLM agents are very good at finding patterns in what they learned, and at
generalizing and recombining them. They lack two things an author of software
needs:

- a memory: what they learn in a session is lost after it;
- the human context: their knowledge comes from texts, and their feedback from
  the software itself, e.g. its tests, not from the people it serves.

So the agents get a specification that a human validated, which is also their
memory, and the human keeps the decisions that need the context.

A specification also makes reasoning possible. It is short and leaves out the
details of the code, so a human or an agent can consider the software as a
whole, and find a contradiction, a missing case or a broken rule before any
test or code is written. Some of these defects would otherwise stay hidden,
e.g. two concurrent accesses that conflict: the tests rarely show them, as
nobody thought of the case.

Human attention is the scarce resource: each rule of Dev43 either protects a
decision of the human or saves their effort.

## Principles

- **The specification comes first.** Written after the code, it would describe
  what the code does, not what was needed. The tests come from it, then the
  code; an error found late is corrected where it was made.
- **The human reviews the specification, and tries the software.** Agents
  produce more tests and code than a human can review, and nobody truly reviews
  a work they did not invest in. The human shapes the specification, so they
  review it; agents check the tests and the code.
- **An agent never changes a decision the human approved.** The change goes
  back to the human.
- **The tests guarantee the code.** They are written before it, and it is
  written to pass them.
- **Each statement is traced.** A statement of behavior has a path, and the
  tests cite the paths they check. So one knows what is covered, and which tests
  a change touches.
- **The specification does not drift from the code.** Every change of behavior
  starts in it, it is short, so little goes stale, and the checks find a test
  that no longer matches its statement.

## The documents

The process and the specification language are described separately, as each
could change without the other.

- [process/](process/README.md): how the work is organised and conducted.
- [specification/](specification/README.md): how to specify.
- [examples/](examples/): five example specifications.

What is planned is in [the backlog](../docs_future/BACKLOG.md).
