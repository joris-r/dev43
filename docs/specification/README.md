# The specification

The specification of a Dev43 project lives in its `docs/`. This folder
documents its form: one file per document, and here the rules they
share.

Documents:

- [model.md](model.md): the state, its types, invariants and
  definitions.
- [operations.md](operations.md): the initial state, the operations
  and their cases.
- [migrations.md](migrations.md): how stored data of an earlier
  form reaches the model.
- [patterns.md](patterns.md): common shapes of `model.md` and
  `operations.md`.
- [ui.md](ui.md): the pages, their elements and their events.
- [api.md](api.md): the calls into the software and their answers.
- [outbound.md](outbound.md): the calls the software makes, and
  their answers.
- [contents.md](contents.md): the communication goals of the texts.
- [design.md](design.md): the mockups and the look rules.
- [scenarios.md](scenarios.md): the journeys, as end-to-end tests.
- [technical.md](technical.md): how the software is built and
  tested.
- [security.md](security.md): the threat model.
- [performance.md](performance.md): the sizes and the response
  times.

## Documents

In `docs/`, each only when needed; `technical.md` and `security.md`
always.

A domain is a folder of `docs/` holding its own documents; its
`README.md` says `Depends on: /tasks, /users.`

The top level is the whole software: it may depend on every domain,
and no domain depends on it. It holds what spans the domains, e.g. the
UI, the scenarios, the threat model. What several domains use, e.g.
shared types, is a domain of its own, which they depend on.

Each statement always holds, in whatever document and domain: a
document adds to the others and never overrides one.

Each document, what it holds, and what its tags mark:

- `README.md`: the index of the documents
  - no tags.
- `overview.md`: the purpose, the non-goals
  - no tags.
- `technical.md`: the stack, the architecture, the conventions, the
  tests
  - untagged, except a rule checked in review and not by a test,
    tagged `!`, e.g. `[!atomic]`.
- `security.md`: the threat model
  - tags for threats.
- `performance.md`, optional: sizes and response times
  - tags for response times.
- `model.md`: all the data, types, invariants
  - tags for invariants and definitions.
- `operations.md`: guards, effects, results
  - tags for cases and definitions.
- `migrations.md`: changes of stored data of an earlier form
  - tags for cases.
- `ui.md` or `_ui/`: the elements of each page, and the events that
  change them
  - tags for elements, events and outcomes.
- `api.md` or `_api/`: calls into the software
  - tags for answers.
- `outbound.md` or `_outbound/`: calls the software makes
  - tags for requests and answers.
- `contents.md` or `_contents/`: the communication goals of the
  texts
  - no tags.
- `design.md` or `_design/`: look rules, mockups
  - no tags.
- `scenarios.md` or `_scenarios/`: documented end-to-end tests
  - no tags: a test cites a scenario by its section path.

## Sections

- One `##` section per type, operation, element or scenario; a type
  or operation has the same name across documents.
- `###` groups items inside a section, in place of a prefix every
  item repeats. A section holds either items or groups, never both.
- The one `#` heading is the title of the document.

## Tags and paths

- A tag starts a line, unique under its heading: `- [empty] …`.
  Brackets only define a tag; a citation is a path.
- A `!` tag marks what no test cites.
- A path follows the headings under the title:
  `/<domain>/<file>/<section>/<tag>`, or
  `/<domain>/<file>/<section>/<group>/<tag>`. At the top level, it
  has no domain: `/operations/quote/too-heavy`.
- Where its document says so, a tag nested under a tagged item is
  unique under it, and its path follows it: an outcome of `ui.md`,
  `/ui/page-board/events/show/shown`.
- Under its section, a path may start with `./`, which stands for
  the path of that section; a group is written: `./view/title` in
  Page Board for `/ui/page-board/view/title`.
- The items of "any of:" or "all of:" carry no tag, since the
  statement above them carries it: an item citing a tag gives its
  path, e.g. `- ./events/save/renamed`.

## Clauses

- One clause per line: a condition, then its outcome.
- A compound condition is a list, "any of:" or "all of:".

## Lists

The items of a section or of a statement are a list:

- numbered when their order matters: the cases of an operation, read
  in order; the keys of a sort; the elements of a page, in display
  order;
- bulleted otherwise: fields, inputs, invariants, definitions, the
  conditions of "any of:" or "all of:".

## Keywords

- The keywords of the form are in English: the labels, e.g.
  `Cases:`, and `When`, `Otherwise`, `Effect:`, `Result:`, `free`,
  `applies`. The content is in the project's language.

## Interfaces

The interfaces say how information and actions flow between the
software and the outside: `ui.md`, `api.md`, `outbound.md`.

- A large interface is a folder in place of its file, `_ui/`,
  `_api/` or `_outbound/`: one file per section, named after it,
  `general.md` included; its `#` title is the section's name. The
  paths stay those of the file: `/ui/page-day/view/grid` for
  `_ui/page-day.md`. Its `README.md` is the map of its sections.
- An interface cites operations; an operation never cites an
  interface.
- An operation that no interface runs is allowed: the model and the
  operations say what may happen, the interfaces what does.
- `## General`, when needed, is its first section: what holds for
  every other one.
- It gives every input of the operation it runs, the caller included,
  e.g. `visitor`, and `now` when the operation takes it.
- It maps what it receives to inputs by type alone, e.g. a language
  kept by the browser that is not a /model/language is read as no
  `language`. A condition on the state is a definition or a guard of
  the operation.
- A value not of its input's type reaches no operation: the interface
  says what it answers.
- An input may come from a fetch of `outbound.md`, made once the
  types of the other inputs are checked. A failed fetch reaches no
  operation: the interface says what it answers.
- Serving a static page or asset runs no operation. In `ui.md`, the
  route of a page says it; in `api.md`, a static file something
  outside relies on is a tagged line.
- The part that runs an operation holds only its binding and one
  line per case of the operation, its tag naming the case, also when
  two say the same: its tags name exactly the cases, and the reserved
  tags of its document. Under `## General`, the answer to an
  inherited case holds for every operation inheriting it, in place of
  its line.
- An interface does not restate what the model and the operations
  say, e.g. that a chosen value stays until changed.

## Examples

- An example only where a statement is ambiguous without it, after
  the rules it illustrates.

## Local names

- A local name, `<word>`, names a value within one case or one
  statement: a new thing a change makes, e.g. `<session>`, or a value
  a displayed text shows, e.g. "No task <number>.".
- The statement that introduces it says what it stands for.
- It stands in backticks, or inside the quotes of a displayed text.

## Definitions

- A definition names a value computed from the inputs and the state,
  for its whole operation or domain.
- It is a pure function of its arguments and the state: it always has
  one value and changes nothing.
- Its arguments follow its name: `The **normal form** of a string`.
  A use gives each one: ``the **normal form** of `title` ``.
- It puts its name in bold, and so does its first use in each
  statement: `[office] An **office email**: …`, then
  ``When `email` is not an **office email**:``. This holds in
  `model.md`, `operations.md`, the interfaces, `security.md` and
  `performance.md`; a displayed text, e.g. a label of a mockup, is
  not a use.
- A definition of constants by keys may be a Markdown table, after
  its line; each column besides the keys is a value it names.
- A use names a definition of its operation or of the one it extends,
  of its domain's `model.md`, or of a domain it depends on.
