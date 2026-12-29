# Script checks

What `check.py` checks, for whoever changes the form or the script. The
agents do not read this list: each finding says what is wrong, and where.

- `check.py spec` reads `docs/`, then `docs/` with the patches of each
  feature applied one after the other. All the sections below but the last
  are its checks. After a patch, it reports only what the patch brings.
- `check.py tests` reads the comments of the test files: [Tests](#tests).

A finding starts with the name of its check, e.g. `[paths]`, and makes the
script fail; a notice does not. A rule of the form that has no line here is
left to the agents.

## Every document

### [paths]

- Every path cited resolves, in `docs/` and in the `BACKLOG.md` of a
  feature. Under its `## Changes of behavior`, a path of `docs/` before
  the increment resolves too.
- A tag is defined once in its section, or under its event in `ui.md`. The
  heading of an event counts as a tag of its page, dialog or component.
- Several tags share a line only in an interface.
- `docs/` cites nothing in `docs_future/`.

### [form]

- The title is `# <domain>: <role>`, as the path of the file gives it; the
  top level has one name in all its titles.
- A section holds only clauses, each a word of its document, in their
  order, once, and followed by a list. Before them, it may have a
  description: one paragraph, without a tag.
- A section has a clause, but for a part and for a state that stores
  nothing.
- The top-level `README.md` has a description.
- There is no table, no code block outside a list, and no `##` named
  `General`. A `###` is an event, only in `ui.md`.
- A document with only its anonymous section has no `##`; neither has a
  file of a folder of one kind, which is one section, but for the events of
  `_ui/`.
- Every operation has `Cases:`.
- No domain has the name of a document, e.g. `model` or `api-worker`.
- In `_design/`, only `general.md` is read: it has the form of `design.md`.

### [names]

- A type or an operation has its name written the same way in every
  document.

### [local-names]

- A local name, `<word>`, stands in backticks or inside the quotes of a
  displayed text.

### [not-testable]

- No statement keeps `(not testable)`, the mark of Dev43 4.11: a `!` tag
  replaces it.

## Domains

### [documents]

- The top level has `security.md`, and `common` has `technical.md`.
- A document is a file or a folder of its kind, never both.
- In a domain, several interfaces of a kind each have a name of their own.

### [depends]

- A domain cites only itself and the domains it declares, never the top
  level.
- Every domain and the top level declare `common`. `common` declares no
  domain, and cites none.
- The top level cites any domain.
- Each domain declared exists, and the dependencies have no cycle.
- Each path under `Refines:` is an operation of a declared domain.
- An operation cites no interface.

The script also lists each changed operation, with its dependent domains
and its refinements: they are the input of the soundness check.

## Model and operations

### [model]

- Each type or state has its shape: `State:`, `Fields:`, `Entity:`, `One of:` or
  `Subset of:`, the last with one type.
- Each field, variant and type is written as the
  [grammar](model.md#grammar) says.
- Each invariant has a tag, and a tag is only in `Invariants:` or
  `Definitions:`.
- A path used as a type is a section of a `model.md`.
- A domain has a section with `State:`, or a first section with only the
  description `Stores nothing.`, any section in `_model/`.
- The name of a state is unique among its domain and those it depends on.
- `Part:` is only on a state, and names a part. With several parts, each state
  has it, and no two states of a domain have the same.
- Each entity is held in one of the fields of a state, other than as the
  key of a map.

### [definitions]

- A definition is a tag, then its signature, under the same name.
- Its name is unique among its domain and those it depends on.
- A call, alone in its backticks, names one of these definitions, at the
  top level one of any domain, and gives each argument.
- No name is in bold.

### [operations]

The cases:

- An operation has one unnumbered case, or numbered cases.
- `Otherwise` is only the last of several cases.
- A numbered case starts with its guard: on its line, or as its first
  item, `- When all of:` or `- When any of:`.
- A guard on the line of its case ends with `:` when items follow, `.`
  otherwise. No effect or result is on that line.
- An `unspecified` case has no `Effect:` or `Result:`. There is one only in
  partial mode: the last `Dev43-Specification` trailer is `partial`.

The parts, when there are several:

- `operations.md` has `Part:` or `Default part:` in its anonymous section. An
  operation has its own `Part:` only with `Default part:`, and another part than
  it.
- An operation names only states of its part, as far as the script can tell.
  With several items under `Part:`, it names none.
- A refinement, or an operation run by an effect, is on the part of the
  operation it is with.

A refinement:

- has the name of the operation it refines;
- names its inputs, and no other;
- lists its cases, all, in order, with their tags, and no other;
- adds no result;
- has items after `applies, and:`, which is never on an `unspecified` case.

### [migrations]

- `migrations.md` is next to a `model.md`.
- A migration has `Part:` and `After:`, when needed, then `Earlier:`, then `Cases:`, in
  the form of `operations.md`.
- It has no `Inputs:`, `Definitions:`, `Refines:` or `Result:`, and no
  `unspecified` case.
- It has `Part:` when its domain has states on several parts.
- It calls nothing, i.e. has no `name(...)` alone in its backticks, whether
  or not a definition has this name: a released migration is frozen, and a
  later definition must not make it fail. It runs no operation.
- `After:` cites only migrations, with no cycle.
- In a domain, only one migration, the first, cites none of its own domain.

## Interfaces

### [interfaces]

In `ui.md`, `api.md` and `outbound.md`:

- A refinement is cited by the path of the operation it refines.
- An interface runs only operations of its part, and calls only an `api.md` of
  another part.

On the clauses whose name starts with `Default`:

- They are only in an anonymous section, which has no clause of the same
  name without `Default`.
- What replaces a default is not the same text.

In `ui.md` and `api.md`, on the answers of a run or of a call, those of the
operation it runs:

- Each case of the operation has its line, unless a default of the document
  or of `common` answers it, and no line has another tag.

In `ui.md`, on the sections and their elements:

- A section is `Page <name>`, `Dialog <name>` or `Component <name>`; a page
  has `Route:`.
- Each item of `Rules:` has a tag.
- A dialog or a component cites no element of a section holding it.
- Brackets only define a tag: a citation is a path.

In `ui.md`, on the events:

- The heading of an event is the last segment of a path, without `!`: lower
  case letters, digits and hyphens.
- An event has `On:`, then `Does:`.
- An element a trigger names is one of the section, a dialog for `close of`;
  a `message` is a send of an `outbound.md`. A trigger in plain words is left
  to the agents.
- A trigger by call gives cases of its operation, or `any answer or
  none`. The event does not make that call. An operation there is of the
  part of the document.
- An event makes at most one call or run, and an outcome none.
- `closes` alone is in a dialog; `closes ./<tag>` names a dialog of the
  section.
- `` goes to `<route>` `` gives the route of a page of a `ui.md`, whatever
  the names of its values.

In `ui.md`, on the calls and the runs:

- Each input that the call does not give itself has a source: an element, a given value, a value of the route,
  a value raised by the trigger, `Default inputs:`, or `with`.
- `Invalid:`, `Outcomes:` and `Failure:` are in this order, under an event
  that calls or runs something.
- An outcome of `Invalid:` has the tag of an input, with no condition, or
  another tag and `When <condition>:`.
- `Failure:` holds one outcome, and may hold others, each with the tag of an
  item of `Invalid:` that holds for the call in `api.md`, or of its `Failure:`
  there, its own or a default, when it has a fetch. An event that calls has
  `Failure:`, its own or a default.
- `Default failure:` holds one outcome, and may hold others, each with the
  tag of a failure or a refusal, in `api.md`, of a call of its documents.
- When the general outcome of `Failure:` is `nothing:` and the call has a
  fetch, its failure has an outcome, of the event or a default.
- `nothing:` is the one item of an outcome tagged `[!<case>]`.

In `api.md`:

- A call has `Call:` or `Trigger:`, then `Runs:`. Each item of `Trigger:`
  has a tag.
- With several parts, a call may have only `Runs:`, without `Answers:`: another
  part calls it.
- Without `Runs:`, it is a static file: only `Call:` and `Answers:`, with
  one answer.
- An item of `Invalid:` has a tag, and says `When <condition>: <answer>`.
- `Failure:` and `Default failure:` hold one tagged item. A call has
  `Failure:`, or a default, when it has a fetch under `With:`.

In `outbound.md`:

- No line runs an operation.
- `After:` cites cases of operations.
- A call has a tagged item under `Request:`.
- When it starts with `Calls <path>`, the path is a call of another part,
  each input that the call does not give itself is given, and `Answers:` has
  the cases of its operation, and no other tag.
- A call has `Failure:`; for a send, it may be a default.
- `Failure:` and `Delivery:`, and their defaults, hold one tagged item
  each.
- `For each:` and `Delivery:` are only in a send.

### [reach], a notice

- It lists the operations that no `ui.md` or `api.md` runs, no `Effect:`
  runs and no operation refines. A refinement is not listed: it runs with
  the operation it refines.
- It lists the calls without `Call:` nor `Trigger:` that no part makes.
- It lists nothing in a project with no `ui.md` and no `api.md`.

## Other documents

### [protocols]

- A protocol has `Goal:` and `How:`.
- A tag is only on an item of `Breaks:`.

### [contents]

- There are no tags.
- Each text has `Goal:`, and another document cites it.

### [technical]

In each `technical.md`:

- A tag starts with `!`, and is on an item of `Stack:`, `Channels:` or
  `Conventions:`.
- That of a domain or of the top level has only `Conventions:`.
- That of `common` has `Test levels:`, `Test budget:` and `Checks:`, with
  a `Full:` item, and `Stack:`, in its anonymous section or in every part.

With one part, there is no section for it, unless `Channels:` says how its
instances exchange messages, and no `Part:` anywhere. With sections of parts:

- The `technical.md` of `common` has `Architecture:` and `Channels:`, and each
  part has a description and `Instances:`, with one item.
- Each interface has `Part:`, its one part, but one of `common` that has only
  its anonymous section.

### [security]

- Each asset and each actor is `<name>: <text>`, its name given once.
- An item of `Trust:` starts with an actor of its domain or of those it
  depends on, any at the top level.
- A threat is a tagged item of `Threats:`, in the section of a boundary.
- A section with `Exposes:` is a boundary. One without it names a boundary
  of a domain its own depends on, any at the top level.
- A threat has `Mitigated:`, with a path, `Accepted:`, or both in this
  order.
- A nested path cites a statement or a section, never a threat.

### [performance]

- `performance.md` is only at the top level.
- Each limit of `Response times:` has a tag, and nothing else has one.
- A path in a limit or under `Load:` is of a page of `ui.md` or a call of
  `api.md`, and in one limit only.

### [scenarios]

- There are no tags.
- A scenario has `Steps:`, a numbered list.
- A path under `Plays:` is a threat with `Mitigated:`, its tag without `!`.

## Features

### [overlap]

- Each patch of a feature applies to `docs/` with the patches before it.

The checks of the sections above also run after each patch, but for three
that read only `docs/` as it is: the citation of `docs_future/`, a document
both a file and a folder, and [reach].

### [outline]

- A feature has a `BACKLOG.md`.
- Each patch is an increment of its outline, not done.
- An increment without a patch names its shape, `code-only`, `tests-only`,
  `fix` or `migrate`, or reads `<Name> done`.

### [open]

- No increment is open in `docs/`.

## Tests

`check.py tests` reads the files it is given, or by default each file with
`test` in its path, outside `docs/` and `docs_future/`.

### [coverage]

- Every path a test cites resolves.
- Every tag without `!`, every event and every scenario has a test.
- No test cites a tag with `!`. To explain a setup, a comment may cite its
  section.
- An `unspecified` case, and the line of an interface answering it, have no
  test.

Some tests cover more than the path they cite:

- the test of a scenario covers the threats it plays;
- the test of a case that a refinement takes as it is, by `applies.`,
  covers the case of the operation refined.

### [recite]

`check.py recite <feature>` reads the same files, and the `paths.txt` of
a feature: the paths that move, `<old> -> <new>` on each line.

- Each line is well formed, and an old path has one line.
- Each new path resolves in `docs/` with the feature applied.
- Every path a test cites resolves there, or has a line.
