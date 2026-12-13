# Document structure, v5 as envisioned

A draft of the specification of a Dev43 5 project.

**Open** marks what is not decided. The skeletons of `api.md`,
`outbound.md` and `performance.md` are first proposals.

## Goals

- Three readers, two authors:
  - the human reads and decides, and may edit by hand;
  - the agent reads and writes, and derives tests and code;
  - the script reads, and checks structure, paths and coverage.
- Where they conflict, the human wins. A shape that exists only for
  the script is cheap to read.
- A specification a human reads easily, through a visual structure.
- The language is prose: neither formal notation nor executable
  specification.
- The specification is closed, then minimal: tests and code derive
  from it without a question to the human, and a line belongs there
  only if another choice would matter to the human.

## Principle

- `model.md` defines the state.
- `operations.md` defines the allowed transitions and reads of that
  state.
- The interfaces define how information and actions flow between the
  software and the outside:
  - `ui.md`: a person acts on a display;
  - `api.md`: something calls the software: another software, a
    command line, a cron job, a migration, an event waking it;
  - `outbound.md`: the software calls something: email, a third-party
    API, files.
- An interface checks a call before the first case of the operation
  it runs: its format, then the type of each input. A call failing a
  check reaches no operation, whoever calls it.
- Safety and liveness: `model.md` and `operations.md` define what is
  safe, the interfaces make it happen. An operation nothing runs is
  allowed.
- Four documents are non-functional:
  - `technical.md`: how it is built and tested;
  - `security.md`: what is defended, from whom;
  - `performance.md`: how fast, and up to what size;
  - `design.md`, with `_design/`: the look.
- The scenarios illustrate the behaviour.
- A part built, released or owned apart has its own specification.
  Its `api.md` is the contract; the `outbound.md` of a caller cites it
  and says what it does on each answer.
- Inside one software, an inner interface, e.g. the calls of a page to
  its server, has an `api.md` only when something outside relies on
  it; its parts are in the Architecture of `technical.md`.

## Moved

Documents, shared rules, the rules shared by the interfaces,
`model.md`, `operations.md` and `ui.md`: now in
[docs/specification/](../../docs/specification/README.md).

## api.md

**Open**: one operation called two ways, e.g. HTTP and a command
line, does not fit one section per operation (finding 8 of the
shipping trial).

```
## General

- [<tag>] <Format of bodies, how the caller is identified.>
- [<case>] <Answer to an inherited case, once.>
- [<tag>] <Request that reaches no operation, e.g. a value not of its type.>

## <Operation>

`<method> <route>` with `<body>`, or `<command> <arguments>`.
Runs <operation>.

- [<case>] <Status and body, or output and exit code.>
```

A call by the system:

```
## <Operation>

[<tag>] <The cron job or event, and when>. Runs <operation>.
```

- A line is tagged with the case it answers: its section runs one
  operation.
- A line cites the values of the result by their names, e.g. `token`.
- Every case of the operation gets its own line, also when two say the
  same; an inherited one may get it under `## General`. A case nothing
  answers says `No answer.`
- A call by the system has no answer lines: nobody receives them.
- A call at a time does only work no other call needs, e.g. deleting
  expired sessions: late, it leaves nothing wrong.
- What must happen is a call by the system, at its time or on its
  event. Its operation finds its work in the state, e.g. each booking
  starting within 24 hours with no reminder sent: run late or twice,
  it does the work once.
- Its trigger is tagged, covered by a test of the schedule where the
  stack allows it, otherwise `!`.

Log out, in both documents:

```
operations.md                     api.md

## Log out                        ## Log out

Extends …/signed-in-request.      `POST /api/logout`, runs …/log-out.

Inputs:                           - [ended] 204, clearing the
- `visitor: …/visitor`             cookie `session`.

Cases:
1. [unauthenticated]
   …/unauthenticated applies.
2. [ended] Otherwise:
   - Effect: the session is
     deleted.
```

## outbound.md

```
## <What is sent or fetched>

For <case of an operation>.

- [<tag>] <Channel, recipient, format.>
- [<tag>] <Its failure.>
```

- The case says what is sent; `outbound.md` says how, and cites the
  text of `contents.md`.
- It is sent once the change of the case is stored; its failure
  leaves that change.

## technical.md

```
# Technical

## Stack

- <Languages, frameworks, storage, main dependencies, where it runs.>

## Architecture

- <The parts and how they talk.>

## Conventions

- <A code rule the human cares about.>

## Tests

- <A test level, and what it observes.>
- The full check: `<command>`, running <tests, lint, types, audit>.
```

- Architecture only when there is more than one part.
- A convention the human does not care about is left to the agent.

## security.md

```
## Assets
## Actors
## Boundaries
## Threats

### <Boundary>

- [<tag>] <Threat on an asset.>
  - Mitigated: <how>.
    - <path of the mitigating statement>
  - Accepted: <what the attacker still gets>.
```

- Only the threats where another choice would matter to the human.
- A mitigation is stated where its behavior lives. One that depends on
  something running, e.g. a cron job, cites `api.md`.

## performance.md

Optional:

```
## Sizes

- <Expected volume or load.>

## Points

- [<tag>] <What could be slow at those sizes.>
  - Met: <how>.
  - Accepted: <what gets slow, and when>.
```

- `## Sizes` gives the expected size of each collection of `model.md`
  with no maximum, and of each input that can be large.
- A point goes with each operation or display going through such a
  collection, unless it is fast at that size.
- The soundness agent checks both.

## contents.md and design

```
## <Text>

<Goal, then structure in reading order.>
```

- Wording is free, except text in backticks. The element of `ui.md`
  or the entry of `outbound.md` that uses a text cites its section.
- `_design/` holds one mockup per page or dialog of `ui.md` with a
  look of its own, named after its section and drawn from it: each
  tagged element, labelled by its tag, in each of its variants;
  `design.md`, the look rules mockups cannot show.

## Scenarios

```
## <Scenario>

<Starting state.>

- <An action through an interface, or what the actor then gets back.>
```

- In plain words; an exact value only when it is the point of the
  step.
- An abuse scenario has an attacker of `security.md` as its actor and
  names the threat it plays.

## Test coverage

It follows the test levels of `technical.md`:

- black box: it starts from the interfaces, reaching the operations
  they run;
- unit, inside the software: it covers the operations themselves.

Then:

- Each scenario is covered by one end-to-end test, at the black box
  level, citing its path, e.g. `/scenarios/first-board`.
- A cited case is covered on each operation that lists it, under that
  operation's path, e.g. `/boards/operations/rename/owner`.
- An event of `ui.md` is covered at the black box level, as each
  variant of the elements it changes.
- A definition is covered through the statements that use it.
- The validity of a type is covered once, through one interface or
  operation; the code check confirms each input is declared with its
  type.
- By exception, a case no test level can reach is tagged `!` and
  checked in review.

## Structure checks

By `check.py`:

- an extension lists every inherited case, in order;
- several cases are numbered, the last one `Otherwise`; one case is
  unnumbered, without a guard;
- `<case>`, in `[<control>:<case>]` or `[data:<case>]` of `ui.md`, is
  a case of the operation that event runs, and each case has its
  line; in `[<case>]` of `api.md`, of the operation named above it;
- in `ui.md`, an event `[<control>:<action>]` names a control of its
  section, `[<dialog>:close]` a dialog of it, and a `[<tag>]` cited
  an element of it;
- each input of an operation `ui.md` runs has a source, by name or
  listed;
- a list "in turn:" is numbered;
- a `<word>` stands in backticks or quotes.

As a notice, not an error: the operations no interface runs, no
`Effect:` line runs and no operation extends.

One clause per line, rules after contents, and each placeholder saying
what it stands for are checked by the author and the soundness agent.

## docs_future

```
docs_future/
  BACKLOG.md            the project backlog
  <feature>/
    BACKLOG.md          description, ## Outline, ## Lessons, ## For the human
    <n>.patch           git patch of docs/ for increment n
```
