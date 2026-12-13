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

Documents, shared rules, `model.md` and `operations.md`: now in
[docs/specification/](../../docs/specification/README.md).

## ui.md

**To apply** when `ui.md` moves to `docs/specification/`: the tree
of elements is a numbered list, as order matters. What an element
holds is a numbered list; its rules are a bulleted list after it.

ui.md comes first: it gives the structure of the interface, and the
mockups of `_design/` are drawn from it. It links the screen to the
operations: what each element shows, and what each event changes or
runs.

```
## General

- [<tag>] <What every page does, e.g. what each operation takes
  implicitly.>
- [<case>] <Outcome of an inherited case, once, for every page.>

## Page <name>

At `<route>`.

- [<tag>] <Element>: <what it shows>; initially <its value>.
  - [<tag>] <Element inside it.>
- [<tag>] <Element>: <what it follows>, <if not always>.
- [<tag>] <Control> "<label>".
- [<tag>] Dialog <name> or Component <name>, closed.

- [<tag>] <Rule on those elements.>

Events:
- [arrive] <Changes, or runs, on arrival.>
- [<tag>] Every <duration>: <changes, or runs>.
- [<control>:<action>] <Changes, or runs, opens, closes, goes to.>
- [<control>:<action>] Runs <operation> with:
  - `<input>`: <its source, when not by name>.
- [<control>:<case>] <What changes on the screen.>
- [data:<case>] <What changes on the screen.>
- [<dialog>:close] <Changes, or runs.>
```

- A section is named after its kind, then its name: `Page <name>`,
  `Dialog <name>` or `Component <name>`. A dialog or a component
  starts with `Given <values>.` in place of `At`, when it has values.
- A section has two parts:
  - its elements: what it presents, a tree in display order: top to
    bottom, then left to right; nesting follows the screen;
  - `Events:`, each event with what it changes.
- An element is tagged when a mockup, a test, a rule or an event
  points at it. A tag is unique in its section; an element cites
  another as `[<tag>]`.
- Every value shown is a field, a definition, a given value, or a
  result of an operation.
- An element states one of:
  - its initial value, e.g. `initially empty`, `initially hidden`;
  - what it follows, always up to date: its data, the clock or
    another element, e.g. `if not started`, `the day of the last
    [data:day]`.
- An event changes only the elements it names. Every other element
  keeps what it shows; undoing a change takes an event of its own.
- Arriving on a page or opening a dialog starts its elements from
  their initial values. Typing in a field changes only that field.
- An event is one of:
  - `[arrive]`: arrival on the page;
  - a timer, tagged, `Every <duration>:`;
  - an action on a control, `[<control>:<action>]`: `click`, or
    `change` for a choice;
  - a result of the operation an event ran,
    `[<control>:<case>]` for the control whose action ran it, or
    `[data:<case>]` for the operation whose result the section
    shows;
  - a dialog closing, `[<dialog>:close]`, on the section holding it.
- An event does any of, in order:
  - changes elements of its section;
  - runs an operation: `Runs <operation>.`;
  - opens a dialog, given values;
  - closes its dialog;
  - goes to a page.
- An input of an operation takes the element, the given value or the
  value of the route of its name, or what `## General` gives. Any
  other input is listed under `Runs … with:`, one per line:
  `` `<input>`: <source>``.
- Every case of an operation the section runs has its event line,
  also when two say the same, unless `## General` gives it.
- Under `## General`, the outcome of an inherited case holds for every
  operation inheriting it, on any page.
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
- It changes only what is on display. A condition on the model, a
  change of it, or a computed input belongs to an operation.

A page and its dialog:

```
## Page Board

At `/boards/<id>`.

- [title] The board's title of the last [data:shown]; empty before it.
- [cards] Its cards, in order.
  - [card] A card: its title.
    - [rename] Button "Rename".
- [dialog] Dialog Rename, closed.

Events:
- [arrive] Runs /boards/operations/show-board.
- [data:shown] [title] and [cards] show its result.
- [data:unknown] [title] shows "This board no longer exists."
- [rename:click] Opens [dialog] with the card.
- [dialog:close] Runs /boards/operations/show-board.

## Dialog Rename

Given `card: /boards/model/card`.

- [title] Text field for a title; initially the card's title.
- [message] Initially hidden.
- [save] Button "Save".
- [cancel] Button "Cancel".

Events:
- [save:click] Runs /boards/operations/rename with:
  - `id`: `card`.
- [save:renamed] Closes.
- [save:unknown] [message] shows "This card was deleted."; [save]
  disabled.
- [cancel:click] Closes.
```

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
- `session: optional string`        cookie `session`.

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
