# The specification

The specification of a Dev43 project lives in its `docs/`. This folder
documents its form, for a human: one file per document, and here the
rules they share, with the reasons behind them.

To specify is to describe the software explicitly: a reader learns from the
text alone what it is and does, and nothing that matters is left to be deduced,
or found in the code.

The language is semi-formal. Its structure is fixed, so that a script can check
it and the tests can cite it: the clauses, the tags, the paths, the types, the
cases. Within it, the statements are in plain words, precise enough to test, so
that a human can read and validate them. It is neither executed nor proved: an
agent checks by reasoning that it is sound.

To read a specification, the agents have a summary in the
[core skill](../../skills/core/SKILL.md). To write one, they work from a
shorter version, in
[skills/specification/](../../skills/specification/): the logic of each
document, its constraints and some advice. A rule is a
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
- [protocols.md](protocols.md): the study of an algorithm whose actions
  may overlap or fail.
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

In `docs/`, each only when needed; `security.md` at the top level and
`technical.md` in [`common`](#what-common-gives) always.

A domain is a folder of `docs/` holding its own documents; its
`README.md` lists, under `Depends on:`, the domains it depends on.

The top level is the whole software: it may depend on every domain,
and no domain depends on it. It holds what spans the domains, e.g. the
UI, the scenarios, the threat model.

The domain `common`, in `docs/common/`, always there, is the other end:
every domain and the top level depend on it, and list it under
`Depends on:`; it depends on none. It has any document a domain has.
It holds what every domain shares and that names nothing of one of them:
how the software is built, in its `technical.md`, and e.g. shared types, a
component, how every dialog closes. Its interfaces
hold for [those of every domain](#what-common-gives).

What only some domains use is a domain of its own, which they list.
What names something of a domain, for the whole software, is at the top
level.

A domain does not take the name of a document, e.g. `model` or
`api-worker`: `/model/task` would have two readings.

Each statement always holds, in whatever document and domain: a
document adds to the others and never overrides one. The
[semantics](#semantics) say what a statement binds, and what silence
means.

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
- `protocols.md`, optional: a goal over several actions, and what may
  break it
  - tags for the breaks a test checks.
- `contents.md`: the communication goals of the texts
  - no tags.
- `design.md` or `_design/`: look rules, mockups
  - no tags.
- `scenarios.md`: documented end-to-end tests
  - no tags: a test cites a scenario by its section path.

## Index

`README.md`, in each domain and at the top level; its description and
`Non-goals:` always at the top level, in a domain only when needed:

- Its [description](#descriptions): what the software, or the domain, is
  for.
- `Non-goals:`: the needs the human ruled out, each one a reader would
  expect otherwise.
- `Depends on:`: one domain per item, its path linked to its
  `README.md`, then its role: `- [/time](../time/README.md): instants
  and dates.` The top level depends on every domain: the list is the
  index of the domains. Every domain but `common` lists `common`.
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
- A section, anonymous or not, holds only clauses, after its
  [description](#descriptions) when it has one. A clause is its word on its
  own line, then a list:

  ```markdown
  Inputs:
  - `session: optional /accounts/model/session`
  ```

  A clause of one value is still a list. The words of each document
  are in its file, in their order, each at most once per section.
- The form is there to help say things, not to limit what may be said:
  - the clauses, the tags, the paths, the types and the cases are fixed:
    the other documents, the tests and the script rely on them;
  - the wordings a clause proposes, e.g. `./message shows <value>`, are the
    usual ones. Each has a precise meaning: it is used when it says what is
    meant;
  - anything else that has its place in the clause is written there in plain
    words, precise enough to test, without a mark. It says what it means,
    and nothing more.
- What has its place in no clause is written in plain words in the nearest
  one, and marked for the human. A clause may be missing: the final review of
  the increment reports it as a point on the plugin.
- A `###` is an [event of `ui.md`](ui.md#events), the one sub-section with
  clauses of its own. There is no other, and no table.

### Descriptions

Any section may start with a description, before its clauses; so may the
anonymous one, under the title:

```markdown
## Session

A signed-in browser.

Entity:
- `user: /accounts/model/user`
```

- It says what the thing is, in one paragraph, without a list or a tag.
- It is there only when the name does not say enough. It is required at the
  top of the top-level `README.md`, and in each
  [part](technical.md#parts).
- A behavior found only there is a missing statement.

## Folders of one kind

- A large document is a folder in place of its file, `_<kind>/` for
  `<kind>.md`, once the human chooses it, on the agent's proposal: a
  kind is in one form, never both.
- Each file of the folder is one section of `<kind>.md`, named by its
  slug and titled `# <domain>: <section>`. The anonymous section is
  `general.md`, titled `# <domain>: general`. A file holds no `##`, but
  for the events of `_ui/`: the title stands for the `##`, so each event is
  a `##` in place of a `###`.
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
- An event of `ui.md` is named by the last segment of its path:
  `### save-click` in Page Board is `/ui/page-board/save-click`, and its
  outcomes follow it, `/ui/page-board/save-click/renamed`. Its path is
  cited and tested as that of a tag.
- Under its section, a path may start with `./`, which stands for
  the path of that section: `./title` in Page Board for
  `/ui/page-board/title`, also inside an event.
- The items of "any of:" or "all of:" carry no tag, since the
  statement above them carries it.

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
nested: the changes of an outcome, the ruling of a threat.

## Reserved words

The words of the form are in English; the content, tags included, is in
the project's language. Each word is reserved only where it is read:

- a line of its own: the clause words, e.g. `Cases:`, those of each
  document in its file;
- in a statement: `When`, `Otherwise`, `any of:`, `all of:`;
- in a case: `Effect:`, `Result:`, `runs`, `applies`, `unspecified`;
- as the trigger of an event of `ui.md`: `arrival`, `start`,
  `every <duration>`, `close of`, `message`, `any answer or none`;
- as a description: `Stores nothing.`, in the first section of `model.md`;
- at the start of a request of `outbound.md`: `Calls`;
- as the name of a section: `General`, and in `ui.md`, `Page`, `Dialog`
  and `Component` before the name;
- as the name of a domain: the names of the documents.

A tag is never reserved: `[start]` and `[arrival]` are free.

## Interfaces

An interface is the border of one [part](technical.md#parts), or of the
whole software when it has one part: the messages and the acts of people it
takes, the operations they run, and the messages it sends. `ui.md`, `api.md`
and `outbound.md` are the interfaces.

- An interface cites operations; an operation never cites an
  interface.
- It runs only operations of its own part. To use another part, it calls the
  `api.md` of that part, as
  [Parts and interfaces](#parts-and-interfaces) says.
- The interfaces hold no condition on the state, so that a rule holds
  however the operation is called.
- An operation that no interface runs is allowed: the model and the
  operations say what may happen, the interfaces what does.
- Its anonymous section, when needed, holds what holds for every
  section. A clause that a run, a call or a send may replace with its own
  says so by its name:

  | | `ui.md` | `api.md` | `outbound.md` |
  |---|---|---|---|
  | the source of the inputs | `Default inputs:` | `Default inputs:` | — |
  | the answers to a case | `Default outcomes:` | `Default answers:` | — |
  | a failure, or no answer | `Default failure:` | `Default failure:` | `Default failure:` |
  | a send not finished | — | — | `Default delivery:` |

  The others always hold: `Rules:`, `Format:` and `Invalid:` add up with
  what the section says.
- It gives every input of the operation it runs, the caller included,
  e.g. `session`, and `now` when the operation takes it.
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
- A page may be unable to check a value it sends to another part, e.g. the
  content of a file: it leaves that to the `Invalid:` of the `api.md`, and
  answers the refusal under its own `Failure:`.
- An input may come from a fetch of `outbound.md`, made once the
  other inputs are checked, their types and the conditions of
  `Invalid:`. A failed fetch reaches no operation: the interface says
  what it answers, under `Failure:`. A page that calls the `api.md` answers
  it under its own `Failure:` too, with the tag of the `Failure:` of the
  `api.md` when it tells it apart, as it does for a refusal of `Invalid:`.
- Serving a static page or asset runs no operation. In `ui.md`, the
  route of a page says it; in `api.md`, a static file something
  outside relies on is a call without `Runs:`.
- What runs an operation, or calls one of another part, holds only its
  binding and one tag
  per case of the operation, the tag naming the case: its tags name
  exactly the cases. Cases with the same answer share its line,
  `- [member], [other]`, each keeping its own path. What is not a
  case, e.g. no answer in `ui.md`, has a clause of its own. A default
  answer holds for every operation with a case of that tag, unless the run
  or the call has its own line for it, giving another answer. It suits a
  guard several operations share, e.g. `[unauthenticated]`.
- The line of an `unspecified` case says `Unspecified.`
- An interface does not restate what the model and the operations
  say, e.g. that a chosen value stays until changed.

### Parts and interfaces

- Each document of an interface is one interface: its anonymous section
  holds for it alone, but in [`common`](#what-common-gives), and what a
  rule says of `ui.md`, `api.md` or `outbound.md` holds for each.
- When the software has several [parts](technical.md#parts), an interface
  is of one part, which its anonymous section names first: `Part:`, then
  `- /common/technical/server`.
- Several interfaces of a kind in one domain each have a name of their
  own, after the kind: `api-public.md` and `api-worker.md`, or
  `_ui-admin/`. The title and the paths follow: `# Board: api-worker`,
  `/api-worker/create-task`. The name is the interface's, not the
  part's: one part may have two.
- Calls of different natures are different interfaces, also in software
  in one part: HTTP and a command line are `api-http.md` and
  `api-cli.md`, each with its own `Format:` and `Invalid:`.
- Programs that share the data of a part are interfaces of that part, e.g.
  a server and a command line on one database.
- Between two parts, or two instances of one, there are only messages, on
  one of the [channels](technical.md#channels):
  - the `api.md` of a part lists every call it accepts, those of the other
    parts included;
  - `ui.md` calls it by an event: `calls /api-http/book`;
  - `outbound.md` calls it by a send or a fetch, from a part or a moment
    without a screen: ``Calls /stock/api/reserve with `product` ``.
- The caller gives the inputs of the operation, but those that the call
  itself gives, by its `Default inputs:` or its `With:`. Each side gives
  only what it has: e.g. a page the fields, the server its clock.
- The answer to a call from another part tells apart the cases of its
  operation whose outcomes differ. No answer may come, and the caller says
  what it does, under `Failure:` in `ui.md` and `outbound.md`. The
  transition may have happened or not.
- One call is three actions, each at once, on one instance: the caller
  sends, the part called runs its operation, the caller receives the
  answer. Other things happen between two of them. An algorithm that
  this makes hard has a place to be studied:
  [protocols.md](protocols.md).
- An answer may change the state of the part that receives it, by an
  operation of that part, which one of its interfaces runs.
- A message to a part with many instances says which ones it is for, from
  the state of the sender, e.g. "the phones of `booking.user`". An answer
  goes back to the instance that called.
- Work that waits inside a part, e.g. in a queue, is in its state: an
  operation adds it, and a call by the system handles it.

### What common gives

- The anonymous section of an interface of `common` holds for the document
  of the same name in every domain and at the top level:
  `common/ui.md` for each `ui.md`, `common/ui-admin.md` for each
  `ui-admin.md`.
- It gives:
  - in `ui.md`: `Rules:`, `Default outcomes:` and `Default failure:`;
  - in `api.md`: `Format:`, `Invalid:`, `Default failure:` and
    `Default answers:`;
  - in `outbound.md`: `Format:`, `Default failure:` and
    `Default delivery:`.
- `Part:` and `Default inputs:` are of their document alone: each document
  gives its own. An interface of `common` that holds only defaults has no
  `Part:`, since it may serve several parts.
- The closest default applies: what the run, the call or the send says,
  else the default of its document, else that of `common`. The rules,
  the formats and the refusals of `Invalid:` add up, those of `common`
  first.
- A domain does not repeat them. It may cite one:
  `/common/ui/general/close`.

## Examples

- An example only where a statement is ambiguous without it, after
  the rules it illustrates. It binds as they do.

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
  `expired(session, now)`.`` It gives each argument, in order:
  an input, a local name, a value, a field or another call.
- A dot reaches a field: `session.user`. A field of the state
  is reached from the name of the state, in lower case, with hyphens for
  spaces: `accounts.users`, `kept-session.token`. An answer of an interface
  reads the state after its operation.
- A definition by keys nests one item per key, its value after it:

  ```
  - [rate] `rate(zone: /model/zone): /model/price`:
    - `eu`: 5 €;
    - `world`: 12 €.
  ```
- Its name is unique among its domain and the domains it depends on.
  A document calls the definitions of these; at the top level, of any
  domain.
- A value left open within limits is no definition, since
  it is not one value: a definition says whether a value fits, and the
  effect takes any such value.

  ```
  - [free-slug] `free-slug(slug: string, name: string, taken: set of string): boolean`:
    all of:
    - `slug` has 1 to 60 characters, ASCII letters, digits or `-`;
    - `slug` is not in `taken`;
    - `slug` starts with the first ASCII letter of `name`, if any.
  ```
- State the steps of a computation only when they matter: someone would
  look at a result and object to it. Otherwise state the properties of the
  result.

## Grammar

What every document shares. Each document gives its own grammar, in the
same notation: `::=` defines, `|` separates choices, `[ x ]` is optional,
`{ x }` repeats zero or more times, `"…"` is fixed text, `<…>` is free
text. Nesting is by indentation.

```
document    ::= title [ description ] { clause } { section }
title       ::= "# " <domain, or software at the top level> ": " <role>
section     ::= "## " <name> [ description ] { clause } { event }
event       ::= "### " <last segment of its path> { clause }
description ::= <one paragraph>
clause      ::= <word> ":" item { item }
item        ::= ( "- " | number ". " ) [ tags ] <statement> { item }
tags        ::= "[" tag "]" { ", [" tag "]" }
tag         ::= [ "!" ] <letters, digits, - or :>

path        ::= section-path { "/" tag }
              | "./" tag { "/" tag }
section-path
            ::= [ "/" <domain> ] "/" document-name "/" <section>
document-name
            ::= <kind> [ "-" <interface> ]

local-name  ::= "<" <word> ">"
call        ::= <definition> "(" [ value { ", " value } ] ")"
                { "." <field> }
value       ::= <input> | local-name | <literal> | call
              | value "." <field>
```

- What comes before the first `section` is the anonymous section; in a
  path, `<section>` is then `general`.
- The grammars of the documents leave out `description`, but where it is
  required. A section always has a clause, but for a part and for the state
  of a domain that stores nothing: a description may be all they have.
- `event` is only in `ui.md`.
- In a path, each name is its slug: lowercase, without accents, spaces
  to hyphens, other characters dropped, and a tag without its `!`.
- Several tags share a line only in an interface.
- A `call` stands alone in its backticks.

The `README.md` of a domain or of the top level:

```
index       ::= title [ description ] [ non-goals ] [ depends-on ]
                [ documents ]
non-goals   ::= "Non-goals:"   { "- " <need ruled out> "." }
depends-on  ::= "Depends on:"  { "- [/" <domain> "](" <link> "): "
                                 <role> "." }
documents   ::= "Documents:"   { "- [" <file or folder> "](" <link> "): "
                                 <role> "." }
```

## Semantics

### What a statement binds

- **It always holds**, for the software as a whole, or in each instance of
  the part it is about: no statement is the
  exception of another. An exception is in the statement itself, or in the
  name of its clause, `Default …:`.
- **Two statements that cannot both hold** are a defect of the
  specification, an example against its rule included. Neither wins: the
  human decides which one changes.
- **A path adds nothing**: it stands for the statement it cites, as
  written there.

### What silence means

By the [two rules](../README.md#the-two-rules), a choice is
written when it matters: a competent author could have chosen otherwise,
and the human would care. What does not matter is left open, unless the
specification would not be closed without it.

What the specification does not say is one of three things:

- **A behavior nobody wrote**: the software does not have it. A change of
  the state, an answer, a display, a refusal or a call that no statement
  gives is a defect, even a useful one, e.g. an account locked after 5
  failed logins. If it is needed, it is a missing statement, and it is
  added to the specification first.
- **A detail of a behavior that is written**, e.g. the order of a list
  that gives none: it is free, and no test checks it. An agent that thinks
  it matters marks it.
- **How the software is built**: it is free when easy to undo; costly to
  undo, it goes to the human, as
  [technical.md](technical.md#what-is-written-and-what-is-not) says.

Two things are no added behavior:

- what the platform does by itself, e.g. a 404 on an unknown address. An
  agent that thinks it matters marks it, e.g. an error page in
  English in a French application;
- a protection against a common flaw of the stack, e.g. escaping what a
  page shows, as long as no one using the software as specified sees
  it.

In partial mode, silence on a zone not yet specified means nothing of
this: the existing behavior stays, and the zone is specified before it
changes.

### What the index binds

- **Its description** says who the software is for and which need it meets.
  Like any [description](#descriptions), it gives no behavior; a rule it
  sums up agrees with its document. The agents judge by it what the
  human would care about, and a change that goes beyond it goes to the
  human.
- **`Non-goals:`** binds the agents, not the software, which already lacks
  what nobody wrote. An agent does not propose a non-goal, mark it as
  missing, or prepare the code for it. Only the human lifts one, under
  supervision too.
- The non-goals of the top level hold in every domain.
- **`Depends on:`** lets the domain cite these domains.

### Obligations

- No two statements contradict each other.
- Every behavior the human asked for is in a statement.
- No statement gives a non-goal.
