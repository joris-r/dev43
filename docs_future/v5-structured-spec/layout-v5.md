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
- Interfaces cite operations, never the reverse.
- Safety and liveness: `model.md` and `operations.md` define what is
  safe, the interfaces make it happen. An operation nothing runs is
  allowed.
- Four documents are non-functional:
  - `technical.md`: how it is built and tested;
  - `security.md`: what is defended, from whom;
  - `performance.md`: how fast, and up to what size;
  - `design.md`, with `_design/`: the look.
- The scenarios illustrate the behaviour.

## Documents

In `docs/`, each only when needed; `technical.md` and `security.md`
always.

A domain is a folder of `docs/` holding its own documents; its
`README.md` says `Depends on: /tasks, /users.` The top level spans
domains.

| Document                        | Holds                                      | Tags                    |
|---------------------------------|--------------------------------------------|-------------------------|
| `README.md`                     | index of the documents                     | none                    |
| `overview.md`                   | purpose, non-goals                         | none                    |
| `technical.md`                  | stack, conventions, test levels and policy | only `!`                |
| `security.md`                   | threat model                               | threats                 |
| `performance.md`                | optional: performance                      | points                  |
| `model.md`                      | all the data, types, invariants            | invariants, definitions |
| `operations.md`                 | guards, changes, results                   | cases, definitions      |
| `ui.md`                         | displays and their actions                 | displays, actions       |
| `api.md`                        | calls into the software                    | answers                 |
| `outbound.md`                   | calls the software makes                   | channels                |
| `contents.md`                   | authored texts                             | none                    |
| `design.md`, `_design/`         | look rules, mockups                        | none                    |
| `scenarios.md` or `_scenarios/` | end-to-end tests the human controls        | by section              |

## Shared rules

### Sections

- One `##` section per concept, operation, element or scenario; a
  concept or operation has the same name across documents.
- `###` groups items inside a section, in place of a prefix every
  item repeats. A section holds either items or groups, never both.
- The one `#` heading is the title of the document.

### Tags and paths

- A tag starts a line, unique under its heading: `- [empty] …`. It is
  followed by a word, never by a bracket.
- A `!` tag marks what no test cites.
- A path follows the headings under the title:
  `/<domain>/<file>/<section>/<tag>`, or
  `/<domain>/<file>/<section>/<group>/<tag>`.

### Writing

- One clause per line: a condition, then its outcome.
- A compound condition is a list, "any of:", "all of:" or "the first
  that holds:".
- Numbered list: order matters (display, evaluation, sorting).
  Bulleted list: it does not.
- What an element holds is a numbered list; its rules are a bulleted
  list after it.
- An exception gets its own line.
- A value spoken of more than once is named `<word>`: in backticks
  alone, inside the quotes in a displayed text. The statement using
  it says what it stands for.
- An example only where a statement is ambiguous without it, after
  the rules it illustrates.

## model.md

```
## <Type or concept>

<Meaning.>

- `<field>: <type>`, <meaning>.
  - [<tag>] <Invariant.>
- [input] Given as input: <what is accepted>, stored as <form>.

Definitions:
- [<tag>] <Name>: <rule>.
```

- All the data, and only the data. One concept is the state:
  everything stored.
- A type is the path of a concept, or `integer`, `decimal`, `string`,
  `boolean`, `date`, `time`, `one of a, b, c`, `optional T`,
  `set of T`, `list of T`, `map from T to U`.
- An invariant holds in every state and reads on one state alone.
- A type carries its validity and normalization. An operation is
  defined for values of its inputs' types; each interface says what
  it does with others.
- An input typed as an entity is given by its id; a case of the
  operation covers an id naming nothing.

## operations.md

```
## Initial state

- [<tag>] <State before the first operation.>

## <Operation>

<Purpose, only if unclear.>

<Extends <operation>., if needed.>

Inputs:
- `<name>: <type>`

Definitions:
- [<tag>] <A value the cases compute.>

Cases:
1. [<tag>] When <guard>:
   - Change: <substitution, or skip>.
   - Result: `<name>: <type>`, <value>; or none.
2. [<tag>] Otherwise:
   - Change: …
   - Result: …
```

- A definition, here or in `model.md`, is a pure function of the
  inputs and the state: it always has one value and changes nothing.
- A condition shared by several operations is a definition of
  `model.md`, which their guards name.
- A change shared by several operations is an operation of its own,
  which keeps the invariants alone. A `Change:` line runs it:
  `Change: runs /core/operations/give-name with member, name.`

### Cases

- A case is a guarded command: a guard, a change of the state, a
  result. The result varies from case to case.
- Cases are numbered: each guard includes "and none above holds". The
  last one is "Otherwise", so that every call has a case.
- Every case writes both lines, unless it cites an inherited one. What
  `Change:` does not name stays as it was, within the state of its
  domain and of the domains it depends on.
- A change or a result may be any value such that a condition holds,
  e.g. `an id no card has`: the human does not care which. Its test
  accepts every such value.
- `Change: free.` and `Result: free.` are the widest: any change
  keeping the invariants, any result. A case left to extensions says
  so.
- The change and the result read the state before; a new thing gets a
  `<name>`.
- A result is typed like an input, case by case; several values take
  one line each. Interfaces refer to them by name.
- A call that cannot succeed is an ordinary case: it returns nothing
  from the state.
- A case is known by its name; its status, message or display belong
  to the interfaces.
- A migration is an operation.

### Extension

Extension is declared by `Extends <operation>.` The other relation
between operations is a `Change:` line running one.

An extension is a refinement of the operation it extends. Every
operation can be extended, and each one is a specification: tests cite
its cases, run through any operation extending it.

- Same name, in another domain: the same operation. It adds to the
  changes of its cases, on its own domain's state alone, and never a
  case, e.g. deleting a user also deletes their tasks. It keeps the
  invariants linking the two domains. A new refusal goes in a new
  operation.
- New name: a new operation, starting with the cases of the one it
  extends; its own cases take the place of an inherited free case.
- An extension is explicit: it names its inputs again, each with its
  inherited type or a wider one, and lists every inherited case, in
  order. Its cases read in order for every value, the inherited ones
  first. It restricts an input by a refusing case. A listed case cites
  the one stating it: `[<tag>] <path> applies.`
- An extension may add an input or a result: for every value of a new
  input, it refines the operation it extends. Only its own cases read
  a new input.
- To add to a case: `[<tag>] <path> applies, and:`, then the
  `Change:` it adds.
- The extended operation says nothing of its extensions: what it
  states remains true whatever they add.
- An extension keeps the changes it extends, and narrows what they
  leave open.
- A new case has a tag different from every inherited one.

```
## Item request

Extends /accounts/operations/signed-in-request.

Inputs:
- `session: optional string`
- `id: /boards/model/item`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [unknown] When no item has `id`:
   - Change: skip.
   - Result: none.
3. [owner] When the item is not the user's:
   - Change: skip.
   - Result: none.
4. [other] Otherwise:
   - Change: free.
   - Result: free.

## Rename

Extends /boards/operations/item-request.

Inputs:
- `session: optional string`
- `id: /boards/model/item`
- `title: /boards/model/title`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [unknown] /boards/operations/item-request/unknown applies.
3. [owner] /boards/operations/item-request/owner applies.
4. [renamed] Otherwise:
   - Change: the item has `title`.
   - Result: `item: /boards/model/item`, that item.
```

## ui.md

```
## General

- [<tag>] <Display of an inherited case, once.>

## <Page or component>

At `<route of the page>`.

Shows, top to bottom:
1. [<tag>] <Content.>

- [<tag>] <Rule on those contents.>

Actions:
- [<tag>] <Trigger>: runs <operation> with <inputs>, by its case:
  - [<tag>:<case>] <Display.>
```

- It changes only what is on display: what is open, shown or typed. A
  condition on the model, a change of it, or a computed input is an
  operation's.
- Every outcome of an operation it runs has a display, and every
  value shown is a field, a definition or a result.
- In `[<tag>:<case>]`, `<tag>` makes the path and `<case>` names a
  case of the operation, its own or inherited.
- The display of an inherited case is stated once, under
  `## General`, for an action and for a refresh; it holds for every
  operation inheriting the case.

## api.md

```
## General

- [<tag>] <Format of bodies, how the caller is identified.>
- [<tag>:<case>] <Answer to an inherited case, once.>
- [<tag>] <Request that reaches no operation, e.g. a value not of its type.>

## <Operation>

`<method> <route>` with `<body>`, or `<command> <arguments>`.
Runs <operation>.

- [<tag>:<case>] <Status and body, or output and exit code.>
```

A call by the system:

```
## <Operation>

<The cron job or event, and when>. Runs <operation>.
```

Log out, in both documents:

```
operations.md                     api.md

## Log out                        ## Log out

Extends …/signed-in-request.      `POST /api/logout`, runs …/log-out.

Inputs:                           - [ended:ended] 204, clearing the
- `session: optional string`        cookie `session`.

Cases:
1. [unauthenticated]
   …/unauthenticated applies.
2. [ended] Otherwise:
   - Change: the session is
     deleted.
   - Result: none.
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

Optional. **Open**: its layout; a first proposal, after
`security.md`:

```
## Sizes

- <Expected volume or load.>

## Points

- [<tag>] <What could be slow at those sizes.>
  - Met: <how>.
  - Accepted: <what gets slow, and when>.
```

## contents.md and design

```
## <Text>

<Goal, then structure in reading order.>
```

- Wording is free, except text in backticks. The element of `ui.md`
  or the entry of `outbound.md` that uses a text cites its section.
- `_design/` holds one mockup per element of `ui.md` with a look of
  its own, showing every state of it; `design.md`, the look rules
  mockups cannot show.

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
- A definition is covered through the statements that use it.
- The validity of a type is covered once, through one interface or
  operation; the code check confirms each input is declared with its
  type.
- By exception, a case no test level can reach is tagged `!` and
  checked in review.

## Structure checks

By `check.py`:

- every case has its `Change:` and `Result:` lines, or cites an
  inherited case;
- an extension lists every inherited case, in order;
- cases are numbered, the last one `Otherwise`;
- `<case>` in `[<tag>:<case>]` is a case of the operation named above
  it;
- a list "the first that holds:" or "in turn:" is numbered;
- a `<word>` stands in backticks or quotes.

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

## Open points

Interfaces:

- The order between the checks of an interface and the cases of an
  operation, e.g. bad JSON before the session, bad fields after it.
- How `[<tag>:<case>]` says "every other case", and "no answer".
- The tag often repeats the case: `[ended:ended]`.
- Whether `check.py` lists the operations nothing runs.
- in ui.md, where the action leads to

Performance:

- performance: what is unbounded?

Cost:

- A line and a test path per operation for each inherited case: 25 on
  Minikan, against 5 in v4.
- Separating contents from their rules adds tags.

Topics of their own:

- Time.
- Liveness: what must happen.
- Concurrency.
- Composition: software made of several parts, with contracts between
  them. An inner interface is specified when something relies on it
  from the other side.
- Safety, a rule to state: an operation's cases hold whoever calls it
  and however; nothing reaches the state but through an operation.
