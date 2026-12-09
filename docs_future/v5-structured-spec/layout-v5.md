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
- An interface checks a call before the first case of the operation
  it runs: its format, then the type of each input. A call failing a
  check reaches no operation, whatever its session.
- Safety and liveness: `model.md` and `operations.md` define what is
  safe, the interfaces make it happen. An operation nothing runs is
  allowed.
  - An operation's cases hold whoever calls it, and however: an
    interface holds no condition on the model. The soundness agent
    checks it.
  - Nothing reaches the state but through an operation; a data fix is
    a migration. The review of the code checks it.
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

## Documents

In `docs/`, each only when needed; `technical.md` and `security.md`
always.

A domain is a folder of `docs/` holding its own documents; its
`README.md` says `Depends on: /tasks, /users.` The top level spans
domains.

Each document, what it holds, and what its tags mark:

- `README.md`: the index of the documents
  - no tags.
- `overview.md`: the purpose, the non-goals
  - no tags.
- `technical.md`: the stack, the conventions, the test levels
  - tags only for `!`.
- `security.md`: the threat model
  - tags for threats.
- `performance.md`, optional: sizes and points
  - tags for points.
- `model.md`: all the data, types, invariants
  - tags for invariants and definitions.
- `operations.md`: guards, changes, results
  - tags for cases and definitions.
- `ui.md` or `_ui/`: the elements of each page, what they show and
  run
  - tags for elements and outcomes.
- `api.md`: calls into the software
  - tags for answers.
- `outbound.md`: calls the software makes
  - tags for channels.
- `contents.md`: authored texts
  - no tags.
- `design.md`, `_design/`: look rules, mockups
  - no tags.
- `scenarios.md` or `_scenarios/`: end-to-end tests the human controls
  - tags by section.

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
- Numbered list: order matters (evaluation, sorting). Bulleted
  list: it does not, except a tree of `ui.md`, in display order.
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

### Time

- An operation reading the time has the input `now`, typed in
  `model.md`; the interface gives the clock, a test any time.
- A deadline is a guard on `now`, e.g. a session 6 hours past its
  `created_at`: refused.
- An instant, a date, a time zone or a week is a type or a definition
  of `model.md`.

### Concurrency

- An operation is atomic: calls at the same time act as if one after
  the other, in some order. `technical.md` says how the code ensures
  it; review checks it, unless a test level covers it.
- A display may be stale: the operation guards on the state as it is,
  e.g. renaming a deleted card is `[unknown]`.
- The last write wins, unless the human cares: then the operation takes
  the version seen as an input, and a case refuses a changed item.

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

ui.md comes first: it gives the structure of the interface, and the
mockups of `_design/` are drawn from it. It links the screen to the
operations: what each element shows, and what each control runs.

```
## General

- [<tag>] <What every page does, e.g. what each operation takes
  implicitly.>
- [<case>] <Outcome of an inherited case, once, for every page.>

## Page <name>

At `<route>`.

Data: <operation>, <when>.

- [<tag>] <Element>: <what it shows>, <if not always>.
  - [<tag>] <Element inside it.>
- [<tag>] <Control> "<label>": <opens, closes, or goes to>.
- [<tag>] <Control> "<label>".
  - Runs <operation> with:
    - `<input>`: <its source, when not by name>.
- [<tag>] Dialog <name> or Component <name>, <given values>.

- [<tag>] <Rule on those elements.>

<Operation>, by case:
- [<control>:<case>] <What changes on the screen.>
```

- A section is named after its kind, then its name: `Page <name>`,
  `Dialog <name>` or `Component <name>`. A dialog or a component
  starts with `Given <values>.` in place of `At`, when it has values.
- A section is a tree of elements, in display order: top to bottom,
  then left to right. Nesting follows the screen.
- An element is tagged when a mockup, a test or a rule points at it.
  A tag is unique in its section; an element cites another as
  `[<tag>]`.
- Every value shown is a field, a definition, or a result of the
  operation that loaded it.
- An element shown only sometimes says when: from its data, the
  clock, or a case, e.g. `if not started`, `after [book:taken]`. What
  a case shows stays until the next action in its section.
- The project chooses where the UI lives: one `ui.md` per domain when
  its domains have screens of their own, or one top-level `ui.md`.
- A large UI is a folder `_ui/` in place of `ui.md`: one file per
  section, named after it, `general.md` included; its `#` title is
  the section's name. The paths stay those of `ui.md`:
  `/ui/page-day/grid` for `_ui/page-day.md`. `_ui/README.md` is the
  map: the pages, under each the dialogs it opens, then the
  components.
- A component is a part held by several sections, e.g. a header. The
  element holding it names it, with its values. One held across
  domains goes in the top-level `ui.md` or `_ui/`.
- A control does one of:
  - runs an operation, on a line of its own under the control,
    untagged: `Runs <operation>.`;
  - opens a dialog, given values;
  - closes its dialog;
  - goes to a page.
- An input of an operation takes the element, the given value or the
  value of the route of its name, or what `## General` gives. Any
  other input is listed under `Runs … with:` or `Data: … with:`, one
  per line: `` `<input>`: <source>``.
- `Data:` runs an operation on arrival, and again when an outcome
  says so; the elements show its results. Its outcomes are tagged
  `[data:<case>]`.
- Every case of an operation the section runs has its outcome line,
  also when two say the same, unless `## General` gives it. An outcome
  changes its section, closes it, or reloads the page holding it.
- Under `## General`, the outcome of an inherited case holds for every
  operation inheriting it, on any page.
- It changes only what is on display. A condition on the model, a
  change of it, or a computed input belongs to an operation.

A page and its dialog:

```
## Page Board

At `/boards/<id>`.

Data: /boards/operations/show-board, on arrival.

- [title] The board's title.
- [cards] Its cards, in order.
  - [card] A card: its title.
    - [rename] Button "Rename": opens [dialog] with the card.
- [dialog] Dialog Rename.

Show board, by case:
- [data:shown] Shown.
- [data:unknown] [title] says "This board no longer exists."

## Dialog Rename

Given `card: /boards/model/card`.

- [title] Text field for a title, holding the card's title.
- [message] "This card was deleted.", after [save:unknown].
- [save] Button "Save".
  - Runs /boards/operations/rename with:
    - `id`: `card`.
- [cancel] Button "Cancel": closes.

Rename, by case:
- [save:renamed] Closes; Page Board reloads its data.
- [save:unknown] [message] shown, [save] disabled.
```

## api.md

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
- An outcome line of `ui.md` is covered at the black box level, as
  each variant of an element.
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
- `<case>`, in `[<tag>:<case>]` of `ui.md` or `[<case>]` of `api.md`,
  is a case of the operation named above it, and each case has its
  line;
- a `[<tag>]` cited in `ui.md` names an element of its section;
- each input of an operation `ui.md` runs has a source, by name or
  listed;
- a list "the first that holds:" or "in turn:" is numbered;
- a `<word>` stands in backticks or quotes.

As a notice, not an error: the operations no interface runs, no
`Change:` line runs and no operation extends.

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
