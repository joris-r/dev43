# The specification

The specification of a Dev43 project lives in its `docs/`. This folder
documents its form, for a human: one file per document, and here the
rules they share, with the reasons behind them.

To read a specification, the agents have a summary in the
[core skill](../../skills/core/SKILL.md). To write one, they work from a
shorter version, in
[skills/specification/](../../skills/specification/): the logic of each
document, its constraints and, when useful, some advice. A rule is a
constraint there only if breaking it fails a script check, misleads a
reader, or leaves the specification open or contradictory; the rest is
advice or left to the agent, so that it can handle a subject the form
did not foresee. A change of the form is decided here first, then carried
to both.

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
- [checks.md](checks.md): what the script checks.

## Documents

In `docs/`, each only when needed; `technical.md` and `security.md`
always.

A domain is a folder of `docs/` holding its own documents; its
`README.md` lists, under `Depends on:`, the domains it depends on.

The top level is the whole software: it may depend on every domain,
and no domain depends on it. It holds what spans the domains, e.g. the
UI, the scenarios, the threat model. Its `technical.md` is the opposite,
the root: it holds in every domain, which may all cite it, and it cites
none. What several domains use, e.g. shared
types, is a domain of its own, which they depend on.

Each statement always holds, in whatever document and domain: a
document adds to the others and never overrides one.

Each document, what it holds, and what its tags mark:

- `README.md`: the purpose, the non-goals, the index of the documents
  - no tags.
- `technical.md`: the stack, the parts, the conventions, the tests
  - untagged, except a rule checked in review and not by a test,
    tagged `!`, e.g. `[!atomic]`.
- `security.md`: the threat model
  - tags for threats.
- `performance.md`, optional: sizes and response times
  - tags for response times.
- `model.md`: the data model, types, invariants
  - tags for invariants and definitions.
- `operations.md`: guards, effects, results
  - tags for cases and definitions.
- `migrations.md`: changes of stored data of an earlier form
  - tags for cases.
- `ui.md`: the elements of each page, and the events that change them
  - tags for elements, events and outcomes.
- `api.md`: calls into the software
  - tags for answers.
- `outbound.md`: calls the software makes
  - tags for requests and answers.
- `contents.md`: the communication goals of the texts
  - no tags.
- `design.md` or `_design/`: look rules, mockups
  - no tags.
- `scenarios.md`: documented end-to-end tests
  - no tags: a test cites a scenario by its section path.

## Index

`README.md`, in each domain and at the top level; `Purpose:` and
`Non-goals:` always at the top level, in a domain only when needed:

- `Purpose:`: what the software, or the domain, is for.
- `Non-goals:`: what it is not for, a capability it lacks included.
- `Depends on:`: one domain per item, its path linked to its
  `README.md`, then its role: `- [/time](../time/README.md): instants
  and dates.` The top level depends on every domain: the list is the
  index of the domains.
- `Documents:`: one document or folder per item, linked, then its
  role.

## Form

Every document has one form:

- One title, `# <domain>: <role>`. The domain is the folder's
  domain, e.g. `Accounts`; at the top level, the software's name. The
  role is the file name: `model` for `model.md`, `index` for a
  `README.md`; in a folder of one kind, the section's name.
- The anonymous section, between the title and the first `##`, holds
  what applies to the whole document.
- Each `##` is one subject: a type, an operation, a page, a call, a
  boundary, a text, a scenario. A type or an operation has the same
  name in every document. No `##` is named `General`.
- A section, anonymous or not, holds only clauses. A clause is its
  word on its own line, then a list:

  ```markdown
  Inputs:
  - `visitor: /accounts/model/visitor`
  ```

  A clause of one value is still a list. The words of each document
  are in its file, in their order, each at most once per section.
- `Statements:` is the generic clause, in any section of any
  document but `design.md`, at any place in it: what no other clause fits,
  tagged or not.
- There are no `###` headings and no tables.

## Folders of one kind

- A large document is a folder in place of its file, `_<kind>/` for
  `<kind>.md`, once the human chooses it, on the agent's proposal: a
  kind is in one form, never both.
- Each file of the folder is one section of `<kind>.md`, named by its
  slug and titled `# <domain>: <section>`. The anonymous section is
  `general.md`, titled `# <domain>: general`. A file holds no `##`.
- The paths stay those of `<kind>.md`: `/ui/page-day/grid` for
  `_ui/page-day.md`, `/ui/general/<tag>` for `_ui/general.md`.
- Its `README.md`, titled `# <domain>: <kind> index`, is the map of
  its sections: `Sections:`, one file per item, linked.
- `_design/` is not a split `design.md`: it holds the mockups, as
  [design.md](design.md) says.

## Tags and paths

- A tag starts a line, unique in its section: `- [empty] …`.
  Brackets only define a tag; a citation is a path.
- A `!` tag marks what no test cites.
- A path follows the headings under the title:
  `/<domain>/<file>/<section>/<tag>`. At the top level, it has no
  domain: `/operations/quote/too-heavy`. The clause words are not in
  the path.
- A tag of the anonymous section has the segment `general`:
  `/operations/general/<tag>`.
- Where its document says so, a tag nested under a tagged item is
  unique under it, and its path follows it: an outcome of `ui.md`,
  `/ui/page-board/show/shown`.
- Under its section, a path may start with `./`, which stands for
  the path of that section: `./title` in Page Board for
  `/ui/page-board/title`.
- The items of "any of:" or "all of:" carry no tag, since the
  statement above them carries it: an item citing a tag gives its
  path, e.g. `- ./save-click/renamed`.

## Clauses

- One clause per line: a condition, then its outcome.
- A compound condition is a list, "any of:" or "all of:".

## Lists

The items of a clause or of a statement are a list:

- numbered when their order matters: the cases of an operation, read
  in order; the keys of a sort; the elements of a page, in display
  order;
- bulleted otherwise: fields, inputs, invariants, definitions, the
  conditions of "any of:" or "all of:". These are still read in the order
  of the text: one may rely on those above it, which hold in "all of:"
  and do not in "any of:".

The lines that continue an item are indented. A nested list stays
nested: the outcomes of an event, the ruling of a threat.

## Keywords

- The keywords of the form are in English: the clause words, e.g.
  `Cases:`, and `When`, `Otherwise`, `Effect:`, `Result:`,
  `unspecified`, `applies`. The content is in the project's language.

## Interfaces

The interfaces say how information and actions flow between the
software and the outside: `ui.md`, `api.md`, `outbound.md`.

- An interface cites operations; an operation never cites an
  interface.
- The interfaces hold no condition on the state, so that a rule holds
  however the operation is called.
- An operation that no interface runs is allowed: the model and the
  operations say what may happen, the interfaces what does.
- Its anonymous section, when needed, holds what holds for every
  section.
- It gives every input of the operation it runs, the caller included,
  e.g. `visitor`, and `now` when the operation takes it.
- It maps what it receives to inputs by type alone, e.g. a language
  kept by the browser that is not a /model/language is read as no
  `language`. A condition on the state is a guard of the operation.
- A value not of its input's type reaches no operation: the interface
  says what it answers.
- A call that no guard of its operation accepts has no transition either:
  the interface says what it answers, under `Invalid:`, by a condition
  that reads only the values of the inputs, e.g. "When `b` is 0".
  - It reads no state, no field of an entity, and no input a fetch
    gives: a refusal that depends on these is a case of the operation.
  - Together, the types and these conditions cover every such call.
  - The guard still protects the state: the condition only gives the
    answer. A definition of `model.md` that both call keeps them alike.
- An input may come from a fetch of `outbound.md`, made once the
  other inputs are checked, their types and the conditions of
  `Invalid:`. A failed fetch reaches no operation: the interface says
  what it answers, under `Failure:` in `api.md`, `No answer:` in `ui.md`.
- Serving a static page or asset runs no operation. In `ui.md`, the
  route of a page says it; in `api.md`, a static file something
  outside relies on is a call without `Runs:`.
- The part that runs an operation holds only its binding and one tag
  per case of the operation, the tag naming the case: its tags name
  exactly the cases. Cases with the same answer share its line,
  `- [member], [other]`, each keeping its own path. What is not a
  case, e.g. no answer in `ui.md`, has a clause of its own. In the
  anonymous section, the answer to a case holds for every operation
  with a case of that tag, in place of its line: it suits a guard
  several operations share, e.g. `[unauthenticated]`.
- The line of an `unspecified` case says `Unspecified.`
- An interface does not restate what the model and the operations
  say, e.g. that a chosen value stays until changed.

### Parts and interfaces

- Each document of an interface is one interface: its anonymous section
  holds for it alone, and what a rule says of `ui.md`, `api.md` or
  `outbound.md` holds for each.
- When the software has several [parts](technical.md#parts), an interface
  is of one part, which its anonymous section names first: `Part:`, then
  `- /technical/server`.
- Several interfaces of a kind in one domain each have a name of their
  own, after the kind: `api-public.md` and `api-worker.md`, or
  `_ui-admin/`. The title and the paths follow: `# Board: api-worker`,
  `/api-worker/create-task`. The name is the interface's, not the
  part's: one part may have two.
- Calls of different natures are different interfaces, also in software
  in one part: HTTP and a command line are `api-http.md` and
  `api-cli.md`, each with its own `Format:` and `Invalid:`.
- An interface may run an operation that its own part does not run. It
  cites only the operation: `Runs on:` of `technical.md` says where it
  runs.
  No answer may come then, and the interface says what it does: `No answer:` in `ui.md`,
  `Failure:` in `api.md`. The transition may have happened or not.
- The part called describes the call in its own `api.md`, running the
  same operation, when something else than the parts of the software can
  reach it, or when the human cares. Otherwise it is left to the agent.
- `outbound.md` has no call to a part of the software.
- Work that waits for a part, e.g. in a queue, is in the state: an
  operation adds it, and a call by the system of that part handles it.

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

- A definition is a pure function of its arguments: it always has one
  value and changes nothing. A condition is one whose value is a
  `boolean`.
- What it reads of the state is in its call: an argument, or a field
  reached from one, e.g. the `created_at` of a `session`. Its rule
  names no other input, nor the state. So a reader sees at each use
  all that it depends on.
- It is total: it has one value for all values of its arguments, i.e.
  those that meet the invariants of their types. When there may be none,
  its type is `optional`, or an argument takes a narrower type, e.g. a
  `/model/weight`, over 0, for a divisor.
- It is well-defined: each part of its rule has a value where it is
  read. What may have none is read only under the condition that gives
  it one:
  - a division: the divisor is not 0;
  - `prices[zone]`: the map holds `zone`;
  - the first, the last, the greatest of a list or a set: it is not
    empty;
  - the data of a variant, the value of an `optional`, the fields of an
    entity: as
    [Building and reading values](model.md#building-and-reading-values)
    says.

  ```
  - [average] `average(notes: list of integer): optional decimal`:
    1. `none` when `notes` is empty;
    2. otherwise, the sum of `notes` / the number of `notes`.
  ```
- It is a tag, then its signature, under the same name:

  ```
  - [expired] `expired(session: /model/session, t: time): boolean`:
    `t` is 7 days or more after `session.created_at`.
  ```
- A signature longer than its line takes one argument per line.
- A use is a call, alone in its backticks: ``When not
  `expired(visitor.session, now)`.`` It gives each argument, in order:
  an input, a local name, a value, a field or another call.
- A dot reaches a field: `visitor.session.user`. A field of the state
  is reached from the name of the state's section, in lower case:
  `state.tasks` at the top level, `accounts.users` in a domain. An
  answer of an interface reads the state after its operation.
- A definition by keys nests one item per key, its value after it:

  ```
  - [rate] `rate(zone: /model/zone): /model/price`:
    - `eu`: 5 €;
    - `world`: 12 €.
  ```
- Its name is unique among its domain and the domains it depends on.
  A document calls the definitions of these; at the top level, of any
  domain.
- A value the human leaves open within limits is no definition, since
  it is not one value: a definition says whether a value fits, and the
  effect takes any such value.

  ```
  - [free-slug] `free-slug(slug: string, name: string, taken: set of string): boolean`:
    all of:
    - `slug` has 1 to 60 characters, ASCII letters, digits or `-`;
    - `slug` is not in `taken`;
    - `slug` starts with the first ASCII letter of `name`, if any.
  ```
- State the steps of a computation only when the human would look at
  a result and object to it; otherwise state the properties of the
  result.
