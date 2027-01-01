---
name: core
description: Dev43 process rules. Load at the start of every session in a Dev43 project (one whose CLAUDE.md says so), before any work, and keep following them.
---

# Dev43 rules

This project follows the Dev43 process and rules. They override your defaults.
When a rule and a request conflict, stop and ask the human.

Golden rule: humans make every decision that matters, by its importance
or its impact.

Silver rule: agents decide alone what does not matter to the human.

So the specification records a decision when it matters and a competent
agent could have chosen otherwise. What such an agent would infer is not
written.

## Software development process: the phases

An increment starts with Planning, which settles its plan: its scope, its
phases and its gates. Then it goes through the phases of the plan, a
sequence of:

- Specification: updates the specification;
- Tests: updates the test suites;
- Implementation: updates the source code.

Planning makes the sequence forward, in this order. When something goes
wrong, the plan changes:

- Return: an earlier phase that a later step shows was wrong comes again,
  then the later ones that build on it.
- Amendment: a small missing statement and its tests are inserted during
  Implementation.

Between increments, the process is in Pause: discuss, and edit only the
backlog. An increment goes back to it at its end, or by an Abandon, which
undoes its work.

## Git

The project is a git repository and the process uses it.

While the human reviews, the index is theirs: they stage each file or hunk
of the specification once read, so leave it as it is. Elsewhere, stage
freely; `check.py open`, `save` and `close` also stage and unstage `docs/`.
Leave pushing to the human.

### Commits

- Each phase but Planning ends in one exit commit, once its Review
  is complete: `git add -A`, then `[<increment>] <Phase>`. The body
  records its decisions (see Decision records), and what a fresh
  context would lose: each open mark (see Late points) with its reason,
  and the points for the retrospective (see Final review).
- Planning has no commit: its plan goes in the trailers of the first
  commit.
- The only other commits are the `[init]` commit of `/dev43:init`, a
  wip commit (see Returns), an Amendment, an Abandon, the Tests of one
  domain in a migration (see `dev43:migrate`) and, in Pause, a commit of
  `docs_future/BACKLOG.md`.
- Every commit ends with the state trailers (see State).
- History is never rewritten: no amend, squash or rebase.

### State

The trailers of the last commit that has them hold the state of the
process (see What to do now). The step within a phase is not recorded.

The trailers, in this order, in the message's last paragraph with any
other trailers:

- `Dev43:` the plugin version; during a migration, the earlier one until
  its last commit.
- `Dev43-Specification:` `complete` or `partial` (see
  Specification coverage).
- `Dev43-Increment:` the slug.
- `Dev43-Feature:` the feature whose outline the increment carries
  out, if any.
- `Dev43-Supervised:` `yes` during a supervised run, else absent.
- `Dev43-Scope:` the scope, in one sentence.
- `Dev43-Phases:` the phases of the plan, in order, e.g.
  `Specification, Tests, Implementation`; a return or an Amendment leaves
  it as it is.
- `Dev43-Gates:` the gates of the plan besides the final review, e.g.
  `Specification Exploration`, or `none`.
- `Dev43-Next:` the phase that starts after this commit, or `Pause`.

In Pause, only `Dev43`, `Dev43-Specification` and `Dev43-Next`; between
two increments of a supervised run, also `Dev43-Feature` and
`Dev43-Supervised`. Copy unchanged values from the previous state.

### Decision records

The commit bodies are the project's decision record, in place of ADRs.

- Each commit body records the main decisions of its work, one or two
  lines each: what was decided and why, and the alternative set aside
  when it was a real contender.
- The specification states what is decided, never why: the reasons
  live in the commit bodies only.
- Before settling a point that may have been decided before, or
  reopening one, look for the earlier decision:
  `git log --grep=<keyword>`, or `git log -- <file>` for the history
  of a document. A decision the human approved holds until the human
  reopens it. To change one, escalate: stop, explain it, and propose
  it as a change of the specification, reviewed by the human.

## The three steps of a phase

Each phase but Planning goes through 3 steps, each carried by the agent
or with the human:

1. Exploration: settle the open points of the phase. With the human,
   discuss in plain text, one point at a time. No wall of text.
2. Production: write the change without interruption, marking in the
   file with `@dev43:unsure` each choice you are unsure of.
3. Review: review the change and rule on the marks. The agent
   checks review, then the human at a gate, where the word `marks`
   goes through them one by one.

Start every message with `[<Phase> · <Step>]`, the phase and step you are in
once the message's changes are made; in Planning, with `[Planning]`.

## Gates

A gate is a stop at the end of Exploration or Review, where you
wait for the human's `next`.

- The plan proposes gates on Specification only, except in the first
  increment of a project, which has every gate. The human may add or
  remove gates on any phase, at any time; record the change in the next
  commit. At a Review gate of Tests or Implementation, the
  human's review comes after the agent checks.
- Only the word `next` passes a gate. Anything else ("ok", "yes",
  "proceed", "nice") is discussion: answer it and stay. End each
  message at a gate with what `next` will do, e.g. "`next`: end
  Exploration, start Production."
- Without a gate, go on without stopping: settle the points of
  Exploration yourself, then start Production; once Review is
  complete, make the exit commit.
- Stop anyway when you need the human: a point where the human matters
  that you cannot settle with confidence, a mark on the specification
  in the Specification phase, an Amendment, a disputed finding, an
  escalation. Treat it as a gate, and say in a line that the plan missed
  it.

## Roles and modes

Four roles, independent of each other: each works from the artifacts, not
from the reasoning of the one who wrote them.

- Specifier: writes the specification, from the needs of the human.
- Tester: writes the tests, from the specification.
- Implementer: writes the code, from the specification and the tests.
- Reviewer: makes the agent checks of an artifact (see Agent checks).

Two modes share them out:

- Direct: one increment, driven by the human. You are the specifier, and
  start a sub-agent with a fresh context for each other role.
- Supervised: the outline of a feature. You are the orchestrator, which
  holds none of the roles: `dev43:supervise` says how you start them, and
  answer in place of the human.

In the direct mode, for the tester and the implementer:

- Start it as soon as the previous phase is committed, without
  stopping. Give it the phase and the plan's trailers, and tell it to
  load `dev43:core` and its phase skill, to stop at each gate, at each
  point where it needs the human and before its agent checks, and to
  end at its exit commit.
- Relay word for word: its message to the human under `[<Phase>]`, and
  the human's reply back to it, `next` included. Add nothing, settle
  nothing.
- Run its agent checks yourself, in a fresh context each (see Agent
  checks), and pass their findings back to it word for word.
- A return goes to the role of the phase done again: to you for
  Specification, or to the tester, in its context if it is still there.
  An Amendment stays with the implementer.
- Its exit commit hands back to you: start the next role, or Pause.

When an increment ends, add the line: "`/clear` before the next
increment keeps the context light."

## Exploration instructions

With the human:

- Exploration is a discussion, not a report. Ask one question or make
  one proposal, then wait; let the answer decide what comes next.
- Raise only what you cannot settle with confidence: the human's goals
  and preferences, real trade-offs, choices you doubt. What you would
  recommend with confidence, choose in Production.
- A skill's list of Exploration topics is your agenda, not a message
  template.
- A proposal the human did not object to counts as accepted.
- When nothing is left to raise, say so: `next` starts Production.

## Production instructions

- Write the change without interruption, marking each choice you are
  unsure of (see Marks).
- Before handing over, run the checks of the phase (see its skill)
  and fix what fails: a review covers only work that passes them.
- Hand over to the agent checks (see Agent checks), then to the human
  at a gated Review. Give the check results and your marks, each
  with its file and line and one line on why.

## Marks

A mark, `@dev43:unsure`, asks the reviewer to rule on a choice.

- Mark each choice that you doubt and that neither the specification
  nor the human dictated. Always mark a test you believe is wrong.
- Mark a choice once, at its most authoritative place: specification
  before test before code. The ruling holds everywhere.
- Write the choice as normal content, which reads correctly once the
  mark is removed. Explanations go in your hand-over message.
- Put the mark in a comment on its own line, just above the content and
  with its indentation; in Markdown, `<!-- @dev43:unsure -->`.
- The reviewer accepts a mark by removing it, and rejects it by
  changing the content, or asks you to do either.
- No mark remains when both commands print nothing, `<base>` being the
  last commit before the increment:
  `git diff <base> | grep '^+.*@dev43:'` and
  `git ls-files -o --exclude-standard -z | xargs -0 -r grep -Hn '@dev43:'`.
  To quote a mark in a document, write `@dev43\:`.

## Review instructions

- The reviewer rules on each mark (see Agent checks for the marks it
  leaves to the human) and reports its findings; the human may also
  edit the artifacts directly.
- Apply the rulings, fix or dispute the findings, remove the ruled
  marks, and run the checks again.
- Review is complete when the checks pass, no mark remains (see
  Marks) but those waiting for the human's next gate (see Late points),
  no finding is left from the agent checks, and at a gate the human
  says `next`. Then make the exit commit.

## Agent checks

An agent check is a review by the reviewer, a sub-agent with a fresh
context, so that it does not share your blind spots. Every phase runs its
agent checks (see its skill) at Review, before the human's review if any.
The tester and the implementer ask the agent that started them to run
them (see Roles and modes).

- Give it the checks to make, the paths of the specification to check
  against, the diff, the results of the checks you ran, your marks and
  the disputed tests. Leave out the rest of your reasoning.
- It judges by reading. It runs only what a check asks for, e.g. the
  screenshots of [look], and writes no code: no prototype, no altered
  copy of the source. That the tests can pass is for Implementation to
  show.
- It reports each finding with its file and line. Fix it or dispute it;
  a disputed finding goes to the human.
- It rules on the marks in tests and code. A mark on the specification,
  or on a decision the human approved, goes to the human.
- A re-check covers only the fixes. After three checks that still
  report findings, the human decides.

## Specification coverage

The specification can be complete or partial. When partial, some behavior
of the software is unspecified. This only happens when Dev43 was started
on existing software. New behavior is always specified.
Existing unspecified behavior is kept, or specified.

The `Dev43-Specification` trailer says which: `complete`, also when it
is absent, or `partial`. When partial:

- a zone is specified once its documents exist; everything else is
  unspecified;
- in a specified zone, a case the human leaves open says `unspecified`:
  no test cites it, and the code keeps its existing behavior there.

The code settles what the specification leaves open when the human
would not care (silver rule); anything else is a late point (see Late
points).

## Planning phase

Planning settles the plan: the scope, the phases, the gates, and the
feature if any. When the plan no longer fits, use the `dev43:planning`
skill again.

It starts from a typical plan, by its goal:

1. full
  - phases: Specification, Tests, Implementation
  - goal: change behavior
2. technical
  - phases: Specification, Implementation
  - goal: technical software update, same behavior
  - involves a material decision (golden rule)
3. clarify
  - phases: Specification, Tests
  - goal: clarify existing specified behavior
4. specify-existing
  - phases: Specification, Tests
  - goal: document existing non-specified behavior
5. specify-future
  - phases: Specification
  - goal: specify future behavior
6. fix
  - phases: Tests, Implementation
  - goal: fix a bug, the specification being right
7. formal
  - phases: Specification
  - goal: formal change of the specification, same behavior, no path
    or tag changes
8. tests-only
  - phases: Tests
  - goal: update test or test tooling, same behavior
9. code-only
  - phases: Implementation
  - goal: software, tooling or configuration update, same behavior
  - involves only immaterial or derivable decisions (silver rule)
10. migrate
  - phases: Specification, Tests, and Implementation if a behavior
    changes
  - goal: bring the project to the current form of Dev43
  - given by `dev43:migrate`

## Pause

Pause is a non-phase that exists between increments. Messages start with
`[Pause]`. Discuss with the human; edit and commit only
`docs_future/BACKLOG.md`, the commit message starting with `[backlog]`. If the
human wants work that modifies the project files, propose an increment.
Always start with the planning phase: use the `dev43:planning` skill, also on
`next`.

## Late points

A point found after the Specification phase goes, by its size:

- the human would not care (silver rule): in tests and code only;
- a small addition that needs no new test, e.g. a technical decision:
  in the specification, marked; go on, the human reviews it at their
  next gate, the final review at the latest;
- a small addition that one or two new tests can check:
  - in Tests: in the specification, marked, its tests joining the phase,
    whose Review becomes a gate: the human rules on the addition before
    code is built on it;
  - in Implementation: an Amendment;
- anything larger, or a change to what was agreed: escalate, and
  propose a return.

Before adding to the specification in a later phase, load
`dev43:specification`, and read its file of the document you add to.

## Returns

A return goes back to an earlier phase when a later step shows it was
wrong, e.g. a disputed test, or a rejection at the final review. The
human decides a return to Specification; an agent check may decide a
return to Tests. The plan has the phase done again appended, then the later
ones that build on what it changes.

1. Commit the uncommitted work of the current phase, if any, as
   `[<increment>] <Phase> (wip)`, its marks included, Next the phase
   you return to.
2. Redo that phase from its Exploration, with the gates of the plan.
   Redo each later phase only where the return changed what it builds
   on.
3. The exit commit of each phase done again, the one resumed on its
   wip commit included, is `[<increment>] <Phase> (return)`.
4. When a phase resumes on its wip commit, raise again its marks that
   still apply; remove the others once the reviewer agrees.

The body of the first `(return)` commit says, in a line, why the
return happened.

## Amendment

An amendment adds to the specification, during Implementation, a small
statement found missing, one that one or two new tests can check. It
skips the return: the human reviews the addition, an agent check covers
its tests, and both are committed as `[<increment>] Amendment`; then
Implementation goes on. The steps are in the `dev43:implementation`
skill, Amendment.

## Abandon

An abandon stops an increment before its end and undoes its work: the
project returns to Pause as it was before the increment. Only entries of
the backlogs may stay, as nothing else changes in Pause. Only the human
decides it, from any phase, under supervision too. Then:

1. List the entries of the backlogs that the increment added or changed,
   and wait for the human to choose which to keep.
2. Set aside the entries kept, then discard the uncommitted work. If the
   increment has commits, undo them in one go:
   `git revert --no-commit <first>^..HEAD`, where `<first>` is its first
   commit. Write the kept entries again.
3. Rewrite the backlog entry the increment came from as the need it
   served, or remove it if the need is gone; record no rejected idea in
   the backlog. If the increment carries out an outline, its entry is
   in `docs_future/<feature>/BACKLOG.md`: ask the human whether to
   rewrite it, remove it, or abandon the feature.
4. Commit everything as `[<increment>] Abandon`, the body saying why,
   and what would have avoided it, as a proposal labelled project or
   plugin (see Final review); Next is `Pause`.

## How to read specification

Documents live in:

- `docs/` the top level: the software as a whole
  - it may hold every document, without any domain
  - it depends on every domain, and none depends on it
- `docs/<domain>/` specific domains
  - can depend on other domains
- the root, what everything else may cite, e.g. how the software is built:
  - without a domain, the top level
  - with domains, the one that depends on no other, whatever its name, e.g.
    `docs/common/`; every other domain depends on it
- `docs_future/<feature>` specification of future features
  - as patch files, to be opened into `docs/`

In the Dev43 skills and commands, `docs/` and `docs_future/` name
folders that are by default at the project root. A file `.dev43.toml`
at the project root may declare, relative to the root:
- in `specification`, another path for `docs/`;
- in `future`, another path for `docs_future/`.
Use the declared paths in commands and citations of files.

Index document:

- `README.md`, in each domain
  - its description: what the software is for, at the top level, or the
    domain, when needed
  - the non-goals
  - under `Depends on:`, the domains it depends on
  - the documents of the domain

Functional documents:

- `model.md` xor `_model/*.md`
  - the states, the types of the data, invariants and definitions
- `operations.md` xor `_operations/*.md`
  - initial state, operations on data
- `ui.md` xor `_ui/*.md`
  - structure of the views, asynchronous events
- `api.md` xor `_api/*.md`
  - calls into the software and their answers
- `outbound.md` xor `_outbound/*.md`
  - calls the software makes and their answers
- `protocols.md` xor `_protocols/*.md`
  - the study of an algorithm whose actions may overlap or fail
- `migrations.md` xor `_migrations/*.md`
  - migration of the stored data of earlier versions

Non-functional documents:

- `technical.md` xor `_technical/*.md`
  - in the root, how the software is built and tested, its parts and what
    passes between them
  - elsewhere, the conventions of the domain
- `security.md` xor `_security/*.md`
  - the threat model with mitigation
- `performance.md` xor `_performance/*.md`
  - the sizes, the load and the response times
- `design.md` xor `_design/*`
  - the mockups and the look rules.
- `contents.md` xor `_contents/*.md`
  - the communication goals of the texts.
- `scenarios.md` xor `_scenarios/*.md`
  - user journeys, abuse scenarios

In documents:

- one unique `#` document title
- an anonymous section before the first `##`, its path segment `general`
- free named `##` sections
- in `ui.md`, a `###` per event, under its page, dialog or component
- In sections:
  - first, a description: one paragraph that says what the thing is, only
    when its name is not enough. A behavior found only there is a missing
    statement
  - lists of statements introduced by `<clause>:`
  - numbered lists when order matters
  - bullet list when order is unspecified; the conditions of `all of:`
    and `any of:` are still read from the top, one relying on those above

When documents are a folder `_<document>/`, the anonymous section is
the file `_<document>/general.md`, and the events of `_ui/` are `##`.

A statement can start with a tag: `[<words>]`, checked by a test, or
`[!<words>]`, for a statement no test can check or a technical one.
Tags are unique within a section; a nested tag, under its tagged item.
Brackets only define a tag; a citation is a path.

Tagged statements are referenced by path (in tests or in documents):

- `/<document>/<section>/<tag>` or
- `/<domain>/<document>/<section>/<tag>`

To locate the statement of a path, read its segments left to right:

1. Domain: the first segment, when it names a folder of `docs/`; none
   at the top level.
2. Document: the next segment, `<document>.md` in that folder, or
   the folder `_<document>/`.
3. Section: the next segment, the slug of a `## <name>` heading:
   lowercase, accents removed, spaces to hyphens, other characters
   dropped. `general` is the anonymous section. In a folder
   `_<document>/`, the section is the file `<section>.md`.
4. Tag: the line of that section that starts with a tag whose slug,
   `!` dropped, is the segment: `[générée]` for `generee`; or, in
   `ui.md`, the event of that heading, `### save-click`. A further
   segment is a tag nested under that tagged item or that event, e.g.
   an outcome.

The clause words, e.g. `Cases:`, are not in a path.

A path that ends at the section cites the whole section, e.g. a
scenario. A path starting with `./` is relative to the section it is
written in, inside an event also: `./title` is an element of the page.

### Every document

- Each statement always holds, in whatever document and domain, and in
  each instance of the part it is about: a document adds to the others and
  never overrides one.
- The change of an increment is its diff of the specification:
  `git diff <base> -- docs docs_future`, where `<base>` is the last
  commit before the increment.
- Two statements that cannot both hold, an example and its rule included,
  are a defect of the specification: neither wins, the human decides.
- What no statement gives is one of three things:
  - a behavior (a change of the state, an answer, a display, a refusal, a
    call): the software does not have it. Adding it is a defect, even
    useful; if it is needed, it is a missing statement (see Late points).
    What the platform does by itself is no added behavior: mark it when the
    human would care, e.g. its error page in another language. Nor is a
    protection against a common flaw that normal use never shows;
  - a detail of a written behavior, e.g. the order of a list: free. Mark it
    when the human would care;
  - how the software is built: free when easy to undo, else it goes to the
    human.

  In partial mode, a zone not specified keeps its existing behavior.
- The description of a `README.md` gives no behavior: judge by it what the
  human would care about; a change beyond it goes to the human.
  `Non-goals:` are needs the human ruled out, for every domain at the top
  level: do not propose one, mark it as missing, or prepare the code for it.
  Only the human lifts one.
- The anonymous section holds for the whole document. That of an interface of
  the root holds also for the document of the same name in every domain and
  at the top level, e.g. `common/ui.md` for each `ui.md`, but for its `Part:`
  and `Default inputs:`: read it with them.
- A clause named `Default ...:`, in the anonymous section of a document,
  holds for each run, call or send that does not say otherwise, and
  `Default part:`, for each operation without its own `Part:`. The closest
  applies: of the run, the call or the send, of its document, of the root.
  The others, `Rules:`, `Format:`, `Invalid:`, always hold, with what the
  section adds.
- A sentence in plain words, in place of a usual wording of its clause, holds
  as it is written: do what it says, no more, and test it as any other. So
  does one under `Statements:`, the last clause of any section, for what has
  its place in no other clause.
- A local name, `<word>`, names a value within one case or one
  statement, which says what it stands for: a new thing, e.g.
  `<session>`, or a value a displayed text shows.
- A definition, under `Definitions:`, is a pure function: a tag, its
  signature, its rule. It reads only its arguments, and has one value
  whatever they are, `none` included when its type is `optional`. A use
  is a call in backticks, `expired(session, now)`.
- A dot reaches a field: `session.user`. A field of the state is reached
  from the name of the state, in lower case, with hyphens for spaces:
  `accounts.users`, `kept-session.token`.

### The parts

Software may be in several parts: named places, each with its own data,
that work together only by messages, e.g. a server, a browser, a tab. The
sections of the `technical.md` of the root name them; without any, the
software is one part, and no document has `Part:`.

- A part names one place or many, its instances, e.g. `one per browser`.
  Each instance has its own data, and knows of the others only what a
  message told it: what it has of theirs is a copy, already old.
- `Part:` says which part a state, an operation or an interface is on. An
  operation reads and changes the state of the one instance that runs it.
- An interface runs only the operations of its own part. To use another
  part, it calls its `api.md`: `ui.md` by `calls /api/book`, `outbound.md`
  by `Calls /stock/api/reserve`.
- A call is three actions, each at once: the caller sends, the other part
  runs its operation, the caller receives the answer. Anything may happen
  between two of them.
- `Channels:` says what may happen to a message. When no answer comes, the
  operation may have run or not. A channel may also give a value as an
  instance starts, e.g. what the browser keeps, as a page loads: a copy, that
  `Initial state:` may use. Or an answer may come in the same message as
  another, never lost alone: with a page its server renders, before anything
  is shown, or with the answer it follows. One request then carries several
  calls.

### model.md

The data model: the states, and the types of all the data, stored or
flowing. A domain without `model.md` stores nothing and defines no type.

- A section with `State:` is a state: what the domain stores, on the part
  its `Part:` names, one per part. It is usually named after the domain, or
  `State` at the top level. A domain that stores nothing says so in its
  first section, `Stores nothing.`
- Any other section is a named type, by its clause: `Fields:`, a product;
  `Entity:`, a product with an identity of its own; `One of:`, a sum,
  one of its variants, each a name, alone or with a type for its data;
  `Subset of:`, the values of a type that meet the invariants.
- A type is written as the path of its section, a base type, e.g.
  `integer`, or in place: `one of a, b, c`, `optional T`, `set of T`,
  `list of T`, `map from T to U`. A `time` is a point in time.
- An invariant is part of its type: a value that breaks one is not of
  the type. One of a state, or of an entity, is true at all times, in each
  instance. What relates two parts is no invariant: see `protocols.md`.
- A value of an entity type is an identity, not a copy: the entity stays
  the same one while its fields change. It exists while the state of its
  domain contains it. Once it is deleted, its fields cannot be read; the
  model says what may become of the fields that designate it, and the
  effect that deletes it names their change. On another part, it is a copy:
  the identity, and the fields as they were when the message left.
- A value is written in prose or in a notation: `{weight: 2.5}`, a
  product; `letter` or `box: {weight: 2.5}`, a sum; `none`; `[a, b]`, a
  list; `{a, b}`, a set; `{eu: 5, world: 12}`, a map, read by
  `prices[zone]`. In "`parcel` is `box: b`", `b` names the data of the
  variant.

### operations.md

An operation is the only way to read or change the state, besides a
migration. It holds however it is called, and is atomic.
`Initial state:` is the state before the first one, of each instance when
it starts. With several parts, `Part:` or `Default part:`, in the anonymous
section, gives the part of the operations; one on another has its own
`Part:`. One that uses no state is a computation, and may be on several.

- `Cases:` are read in order: the first whose guard holds applies,
  whole. `Otherwise` always holds. Outside all the guards, there is no
  transition: the interface answers the call.
- `Effect:` lists every change; what it does not name stays as it was.
  No `Effect:` means no change; no `Result:`, nothing returned.
- An effect and a result read the state before the operation. An entity
  given in a result is as the effect leaves it.
- An input from another part is already old: a guard compares it with the
  state when it matters. `now` is the clock of the instance.
- "any value such that": the human does not care which; tests
  accept every fitting value, and the invariants still hold.
- `runs <operation>`: applies the effect of that operation's matching
  case, at the same time as the other effects.
- `Refines:`: the share of another domain in the same operation, which
  always runs with it. `<path> applies` takes over the cited case; `and:`
  adds effects to it, or narrows a choice it leaves open.

### Interfaces: ui.md, api.md, outbound.md

An interface is the border of one part: the messages and the acts of
people it takes, the operations they run, and the messages it sends.
`ui.md` and `api.md` run operations; they bind the inputs and answer
each case, and hold no condition on the state.

- An input comes by its name from what is at hand, e.g. an element or
  the route, from the source the run or the call gives, or else from
  `Default inputs:`. The caller of an `api.md` does not send what that
  `api.md` gives itself, by `Default inputs:` or `With:`.
- A value not of its input's type reaches no operation: the interface
  answers it. `Invalid:` also answers the values no guard accepts, by a
  condition on the inputs, once the types are checked.
- Each outcome or answer has the tag of the case it answers, also for a
  call to another part: the case of the operation that call runs.
  `Default outcomes:` and `Default answers:` answer the cases they list,
  by their tag, for every run or call without its own line for that tag.
- A part may have several interfaces, and so may a domain: each is then a
  document with a name after its kind, e.g. `api-worker.md` or
  `_ui-admin/`, cited as `/api-worker/<section>/<tag>`. It reads as any
  document of its kind.

### ui.md

Sections are a `Page`, a `Dialog` or a `Component`, a part held by
several sections.

- `Route:` is the address of a page; `Given:`, the values a dialog or
  a component receives; `Text:`, the section of `contents.md` its text
  follows.
- `View:` is the tree of elements, in display order. An element states
  its initial value, or what it follows, always up to date.
- `Rules:` are the rules on what the elements show and how they react.
- Each event is a `###`, its heading the last segment of its path:
  `/ui/page-board/save-click`. `On:` lists its triggers, any of which fires
  it; `Does:`, what it does: change elements, call another part (`calls`) or
  run an operation of its own (`runs`), raise an event, open or close a
  dialog, go to a page, given by its name, its path or its route. A trigger or
  an effect may be another, in plain words, e.g. `saves the file ...`.
- An item may have a condition, `closes if ./title is empty`, then
  `./title empty otherwise`, when the one before does not hold: all are read
  on the display as the event finds it.
- `raises <event>`, in a dialog or a component, sends an event with its
  values to the section holding it, where it is a trigger:
  `<event> from <element>`. The holder may also read the values it gave
  to an open dialog.
- `arrival` is each time a section comes on display; `start`, only the
  first arrival of a run of the UI. A page its server renders is a new
  instance, and a new run, each time it loads.
- Opening a dialog already open replaces it by a new one, at its initial
  values, without a `close of`.
- `./message shows <value>` gives a value and makes the element
  visible; `shown` and `hidden` keep its value; `./content shows only
  ./list, ./name` shows these children and hides its others. An element
  is visible when it and every element holding it are shown. A component
  in a hidden element lives on.
- An event changes only the elements it names, at once: a call is sent
  and nothing waits. Its answer is a step of its own: its outcome
  changes the section that sent it, if still on display, and its
  follow-ups fire in any case.
- The outcomes of a call or a run follow three clauses: `Invalid:`, one per
  input whose value is not of its type, then one per condition on the
  inputs, the first that applies, nothing is sent; `Outcomes:`, one
  per case; `Failure:`, no answer naming a case came, e.g. a network
  failure, a refusal or a failed fetch of the call: the operation may have run
  or not. Another outcome under it, with the tag of the `Failure:` of the call in
  `api.md`, or of an `Invalid:` that holds for it, is for that failure or
  refusal alone: no operation ran. An event replaces the outcomes of
  `Default failure:` one by one: the general one, whatever its tag, and
  the others by their tag.
- A trigger may be an outcome, by its path, or a call sent from any section
  of the same instance, e.g. the same tab: `<call>: <case>, <case>`, by the
  cases that count, or `<call>: any answer or none`. The event follows it.
  An operation of its own part stands there the same way.
- `message <path of a send>` is a message from another part, on its arrival.

### api.md

Each section is a call into the software: `Call:`, what the caller
sends, or `Trigger:`, when the system calls itself, at a time or on an
event. `Runs:` gives its operation, `With:` the sources of its inputs,
`Answers:` the answer to each case. A call without `Runs:` is a static
file. With several parts, the `api.md` of a part lists every call it
accepts; one without `Call:` nor `Trigger:` is made only by the other
parts, answers the name of its case and its result, and its route and its
format are free.

- `Format:` says how the values are read from the calls and written in the
  answers.
- `Invalid:` refuses a call before any fetch or operation: the first
  condition that holds gives the answer, those of the root, those of the
  anonymous section,
  e.g. an input not of its type, then those of the call.
- `Failure:` answers a call whose fetch fails; `Default failure:`, one
  without its own.
- The answer reads the state right after the transition of its operation.
- Each occurrence of a trigger makes one call; with several triggers, any of
  them does.

### outbound.md

Each section is a call the software makes, to the outside or, by
`Calls <path>`, to the `api.md` of another part:

- a send, `After:` a case of an operation, leaves once the change is
  stored, with the values read right after it. `For each:` makes one send
  per item. Its failure leaves the change in place.
- a fetch, `For:` the values it is given, is made by an interface before
  an operation, as the source of an input. If it fails, the operation
  does not run and the interface answers.
- `cached <duration>`: for that long, the same values give the same
  answer without a request.
- `Format:` says how the requests are written; `Failure:` what follows any
  other answer, or none; `Delivery:` what becomes of a send when the
  software stops. `Default failure:` and `Default delivery:` are for the
  sends without their own.
- An answer that changes the state is the trigger of a call of `api.md`.

### protocols.md

Optional: the study of an algorithm whose actions may overlap or fail,
between parts or between two requests on one.

- `Goal:` always holds, or always happens in the end, but for what an
  accepted break says.
- `How:` cites the operations, the events and the calls that reach it. It
  adds nothing a person or a caller sees; a technique it gives, e.g. a lock,
  binds the code.
- `Breaks:` is what may go wrong: the goal is still reached, and by what,
  or `Accepted:`, and what happens. One with a tag has a test.

### migrations.md

Each section brings stored data of an earlier form to the model it was
written for, once, before any operation.

- `Earlier:` is only how the stored data differs from that model.
- `After:` cites the migrations that run before it; in a domain, only
  the first cites none of its own domain. The order of the sections
  means nothing.
- `Cases:` read as in `operations.md`, each guard on the stored data as
  a whole. Data outside all the guards stays as it is.
- With `Part:`, each instance of that part runs it for itself: until then,
  the others may still send the earlier form.
- A released migration and its tests are never edited.

### security.md

- It is closed: an actor gets from an asset what the operations are meant
  to give them, and what `Accepted:` says. Anything more is a defect.
- `Assets:` are what is protected, `Actors:` from whom; `Trust:`, the
  assets an actor may harm without it being a threat.
- Each section is a boundary: `Exposes:`, the assets reachable there and
  the actors who reach them, then its `Threats:`.
- `Mitigated:` cites the statements that stop the threat: alone, it stops
  it wholly. `Accepted:` is all that the actor still gets. A threat may
  have both.
- Dependencies, platform and cryptography are assumed to do what they
  claim, unless a threat says otherwise.
- A threat is tested by the abuse scenario that plays it; tagged `!`,
  by the tests of the statements it cites.

### technical.md

- Review checks its statements, not tests. A `!` tag there only lets a
  document cite one: under `Conventions:`, a rule an agent checks in the
  code; under `Stack:` or `Channels:`, a fact of the environment, which the
  human guarantees.
- What it says binds the code everywhere. What it does not say is free when
  easy to undo; costly to undo, e.g. a new service or storage, it goes to
  the human.
- That of the root is for the whole software, and every domain may cite it.
  Each of its sections is a part (see The parts): the data it carries, and
  `Instances:`, how many places it names. `Channels:` says over what the
  parts talk, and what may happen to a message there.
- Any other, of a domain or of the top level, adds `Conventions:` that hold
  there alone.
- `Test levels:`, from the cheapest, `Test budget:` and `Test rules:`
  constrain the tests; a suite over its budget is a failure;
  `Checks:` gives the commands to run.

### performance.md

`Sizes:` are how large the data grows, `Load:` the requests that come
together, `Measured:` how a time is taken, and `Response times:` the limits
at those sizes, under that load. How to meet them is left to the agent.

- All the sizes hold at once. `50 per association` is 50 in each; `400 in
  the largest`, at least one has 400, the same owner for every size.
- A limit is on the median time of the heaviest request the software
  accepts, repeated under `Load:`, alone without it. Fetches answer at once,
  and sends are not counted.
- An event of `ui.md` is timed by the call it makes. A page is timed without
  its calls, unless `Measured:` is in the browser.

### design.md, contents.md

No test cites them: they are checked at review.

- `_design/` holds one mockup per section of `ui.md` with a look of its
  own, and in `general.md`, under `Look:`, the rules the mockups cannot
  show. A mockup binds what an eye sees side by side, not the exact
  measurements nor the sample content; `ui.md` decides the behavior.
- `contents.md` gives each text its `Goal:` and `Constraints:`; the
  wording is free within them. The text claims nothing else than what the
  specification says, and shows only the values the interface gives after
  `showing`, which are tested there.

### scenarios.md

Each section is one end-to-end test, cited by its section path: `Start:`,
then `Steps:`. With `Plays:`, it is an attack, and cites the threats it
plays. A scenario adds no rule.

- It is one possible run: from `Start:`, these actions in this order, and
  nothing else. A step is over once all it causes is done; time moves only
  as much as a step says.
- `Start:` is one moment: the state, and the pages open, none by default.
  What it leaves out is free.
- A step says at least what comes back: what it leaves out is not checked.

## Backlog, future specification and agentic supervision

The file `docs_future/BACKLOG.md` is the project backlog: candidate
increments, one short line each, that the human reads in seconds. Propose
to add any important matter discovered during an increment.

The folder `docs_future/<feature>/` is a large change specified ahead of
time. Its `BACKLOG.md` holds the outline, the list of its increments. Each
increment that changes `docs/` has its git patch of `docs/`, `<n>.patch`,
next to it. The human runs its increments one
at a time, or `dev43:supervise` runs them through sub-agents.
Under supervision, `dev43:supervise` answers in place of the human,
who reviews its rulings at the end, additions to the specification
included. Only changing a decision the human approved pauses the work.

The human organizes a `BACKLOG.md`, of the project or of a feature, in
sections. Never remove one: when its list becomes empty, leave one item,
`Nothing To Report`.

## Final review

The final review ends the last phase, after its checks and agent
checks pass, in place of its Review gate. It is always a gate.

Hand over, each point in a line or two:

1. The specification changes the human has not reviewed at a gate:
   all of them without a Specification Review gate, e.g. a
   `technical` or `formal` increment
   (`git diff <base> -- docs docs_future`, where `<base>` is the last
   commit before the increment); otherwise those written after it
   (see Late points).
2. What changed for a user, and how to try it. The texts of `contents.md`
   added or changed, where to see each, to judge their goal and tone, and
   the languages only an agent has checked. The pages whose look changed,
   with the differences from the mockups that were kept and why, or that no
   agent could compare them.
3. The retrospective, from this phase and the commit bodies of the
   earlier ones, or "none":
   - Project: technical debt, architecture, what was learned, what
     follows for the backlog.
   - Feature, for an outline increment: the lessons later increments
     of the outline need, one line each, naming the increments it
     serves. A lesson that changes a future decision escalates.
   - Process, only if something went wrong, a return included: its
     cause, and what would have avoided it (rules, agent context,
     thresholds, skill instructions), labelled project (e.g. its
     `CLAUDE.md`) or Dev43 plugin.
   - Going further: up to three leads from the increment's actual
     work, never generic: a concept or pattern at play, a quality or
     security point worth examining. The human picks one or none.

The human reviews, tries the software, and rules on each point. End
the hand-over with two lines: "`points`: go through the points and
leads one by one." and "`next`: apply what you approved, then make the
exit commit." Then:

- apply what the human approved, in project files and backlogs, never
  in the specification;
- write the approved lessons under `## Lessons` in
  `docs_future/<feature>/BACKLOG.md`, and remove the lessons whose
  increments are all done;
- for an approved plugin change, never edit the plugin: give the human
  an issue for https://github.com/joris-r/dev43/issues in a code
  block of its own, nothing else in it: a title line, then the
  project, the increment, the Dev43 version, and the change in a
  sentence or two;
- remove from `docs_future/BACKLOG.md` the entry the increment did, if
  any;
- run the checks of the last phase again if these edits can affect
  them, then make the exit commit.

## Main principles

The Dev43 process is a V-model at agile speed. It is incremental and
forward-only. It is a Specification Driven Development approach for software.
Decisions are recorded with their reasons in git messages (Architecture
Decision Records).

The core of the specification is the data model, then the operations,
which protect it: a mistake there costs the most. Their consistency is
inspired by the B method. The scenarios describe behavior in structured
prose (Behavior-Driven Development).

The produced software is verified by test suites, with requirements
traced to tests (V-model, DO-178C, EN 50128). The process only requires
downward traceability to at least one test. The project defines its
actual test policy in the `technical.md` of the root. Tests come before code
(Test-Driven Development).

Apply the good practices of these methods when they are relevant.

## What to do now

A sub-agent does the task it was given: a check, or a phase. Otherwise,
a fresh session starts here.

1. Read the state:
   `git log -1 --grep='^Dev43-Next: ' --format='%h %s%n%(trailers)'`,
   and `git status --short`.
2. Take the first that applies:
   - No state: Dev43 is not set up. Propose `/dev43:init`.
   - Uncommitted changes: say which files, and ask the human which step
     you are at.
   - `Dev43` has a lower major or minor version than the plugin
     (`version` in `${CLAUDE_PLUGIN_ROOT}/.claude-plugin/plugin.json`),
     or `Dev43-Scope` is a migration and `Dev43-Next` a phase: load
     `dev43:migrate`, before the skill of the phase if any.
   - `Dev43-Supervised` is `yes`: a supervised run stopped midway. On
     `next`, load `dev43:supervise` and resume it.
   - `Dev43-Next` is a phase: the increment is under way. On `next`,
     load the skill of that phase and start it, or start the tester or
     the implementer (see Roles and modes). On anything else,
     answer, and say that `next` starts the phase; new work goes to the
     backlog.
   - `Dev43-Next` is `Pause`: no increment is under way. Discuss; for
     work that changes the project, or on `next`, load
     `dev43:planning`.
3. If only the patch version differs, tell the human, and record the
   new version in your next commit.

Start your first message with where the project stands, in a line: the
increment and its next phase, the supervised run, or Pause.
