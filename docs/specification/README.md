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

This file has four parts, as each document will:

- [Syntax](#syntax): what the text looks like, and the tree it gives. It takes
  as given only the lines, the words and the indentation.
- [Well-formedness](#well-formedness): the conditions on these trees that a
  script can decide.
- [Semantics](#semantics): what the statements mean, and the
  [obligations](#obligations), the conditions that need this meaning, so that
  an agent or the human judges them.
- [Advice](#advice): what helps to write, and binds nobody.

A condition of Well-formedness or an obligation has a name, defined once, in
brackets. Elsewhere it is cited by its path, `/specification/<file>/<name>`,
or `/specification/<name>` for this file, e.g. `/specification/well-defined`.

The documents, in the order to read them, and what their tags mark.
`technical.md` comes before the model, since the others use its parts and its
channels. Each is there only when needed, but `README.md`, `security.md` at
the top level and `technical.md` in `common`, always there:

- `README.md`: the [index](#index), with the purpose and the non-goals
  - no tags.
- [technical.md](technical.md): how the software is built and
  tested
  - untagged, except a rule checked in review and not by a test,
    tagged `!`, e.g. `[!atomic]`.
- [model.md](model.md): the state, its types, invariants and
  definitions
  - tags for invariants and definitions.
- [operations.md](operations.md): the initial state, the operations
  and their cases
  - tags for cases and definitions.
- [migrations.md](migrations.md): how stored data of an earlier
  form reaches the model
  - tags for cases.
- [interfaces.md](interfaces.md): what `ui.md`, `api.md` and `outbound.md`
  share
  - not a document of a project: only a page of this folder.
- [ui.md](ui.md): the pages, their elements and their events
  - tags for elements, events and outcomes.
- [api.md](api.md): the calls into the software and their answers
  - tags for answers.
- [outbound.md](outbound.md): the calls the software makes, and
  their answers
  - tags for requests and answers.
- [protocols.md](protocols.md): the study of an algorithm whose
  actions may overlap or fail
  - tags for the breaks a test checks.
- [contents.md](contents.md): the communication goals of the texts
  - no tags.
- [design.md](design.md), or `_design/`: the mockups and the look rules
  - no tags.
- [scenarios.md](scenarios.md): the journeys, as end-to-end tests
  - no tags: a test cites a scenario by its section path.
- [security.md](security.md): the threat model
  - tags for threats.
- [performance.md](performance.md): the sizes and the response times
  - tags for response times.

## Syntax

### Domains

A domain is a folder of `docs/` holding its own documents. The top level,
`docs/` itself, is the whole software. The domain `common`, in
`docs/common/`, is always there, and may have any document a domain has.

The `README.md` of a domain, or of the top level, lists under `Depends on:` the
domains it depends on.

### Index

`README.md`, in each domain and at the top level:

- Its [description](#descriptions): what the software, or the domain, is
  for.
- `Non-goals:`: the needs the human ruled out.
- `Depends on:`: one domain per item, its path linked to its
  `README.md`, then its role: `- [/time](../time/README.md): instants
  and dates.` At the top level, the list is the index of the domains.
- `Documents:`: one document or folder per item, linked, then its
  role.

### Structure

All documents have the same structure:

- One title, `# <domain>: <role>`. The domain is the folder's
  domain, e.g. `Accounts`; at the top level, the software's name. The
  role is the file name: `model` for `model.md`, `index` for a
  `README.md`; in a folder of one kind, the section's name.
- The anonymous section, between the title and the first `##`, holds
  what applies to the whole document.
- Each `##` is one subject: a type, an operation, a page, a call, a
  boundary, a text, a scenario.
- A section, anonymous or not, holds only clauses, after its
  [description](#descriptions) when it has one. A clause is its word on its
  own line, then a list, even for one value:

  ```markdown
  Inputs:
  - `session: optional /accounts/model/session`
  ```

  The words of each document are in its file, in their order.
- A `###` is an [event of `ui.md`](ui.md#events), the one sub-section with
  clauses of its own.

The structure is there to help say things, not to limit what may be said:

- the clauses, the tags, the paths, the types and the cases are fixed:
  the other documents, the tests and the script rely on them;
- the wordings a clause proposes, e.g. `./message shows <value>`, are the
  usual ones. Each has a precise meaning: it is used when it says what is
  meant;
- anything else that has its place in the clause is written there in plain
  words, precise enough to test. It says what it means, and nothing more;
- what has its place in no clause goes under `Statements:`, the last clause
  of any section, in plain words precise enough to test. The human is told:
  a clause may be missing.

### Descriptions

Any section may start with a description, before its clauses; so may the
anonymous one, under the title. It is one paragraph, without a list or a tag:

```markdown
## Session

A signed-in browser.

Entity:
- `user: /accounts/model/user`
```

### Folders of one kind

- A large document is a folder in place of its file, `_<kind>/` for
  `<kind>.md`.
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

### Tags and paths

- A tag starts an item: `- [empty] …`. Brackets only define a tag; a
  citation is a path.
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

### Statements and lists

- One statement per item: a condition, then its outcome.
- A compound condition is a list, "any of:" or "all of:". Its items carry no
  tag, since the statement above them carries it.
- A list is numbered when its order matters: the cases of an operation, read
  in order; the keys of a sort; the elements of a page, in display order. It
  is bulleted otherwise: fields, inputs, invariants, definitions, the
  conditions of "any of:" or "all of:".
- The lines that continue an item are indented. A nested list stays
  nested: the changes of an outcome, the ruling of a threat.
- An example comes after the rules it illustrates.

### Local names

A local name, `<word>`, names a value within one case or one statement: a new
thing a change makes, e.g. `<session>`, or a value a displayed text shows, e.g.
"No task <number>.". It stands in backticks, or inside the quotes of a
displayed text.

### Definitions

What a definition means is in [the semantics](#what-a-definition-means), and
what it has to satisfy in [its obligations](#obligations-of-a-definition).

- It is a tag, then its signature, under the same name, then its rule:

  ```
  - [expired] `expired(session: /model/session, t: time): boolean`:
    `t` is 7 days or more after `session.created_at`.
  ```
- A signature longer than its line takes one argument per line.
- A definition by keys nests one item per key, its value after it:

  ```
  - [rate] `rate(zone: /model/zone): /model/price`:
    - `eu`: 5 €;
    - `world`: 12 €.
  ```
- A use is a call, alone in its backticks: ``When not
  `expired(session, now)`.`` It gives each argument, in order:
  an input, a local name, a value, a field or another call.
- A dot reaches a field: `session.user`. A field of the state
  is reached from the name of the state, in lower case, with hyphens for
  spaces: `accounts.users`, `kept-session.token`.

### Reserved words

The words of the form are in English; the content, tags included, is in
the project's language. Each word is reserved only where it is read:

- a line of its own: the clause words, e.g. `Cases:`, those of each
  document in its file, and `Statements:` in all of them;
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

### Grammar

What every document shares. Each document gives its own grammar, in the
same notation: `::=` defines, `|` separates choices, `[ x ]` is optional,
`{ x }` repeats zero or more times, `"…"` is fixed text, `<…>` is free
text. Nesting is by indentation.

```
document    ::= title [ description ] { clause } [ statements ]
                { section }
title       ::= "# " <domain, or software at the top level> ": " <role>
section     ::= "## " <name> [ description ] { clause } [ statements ]
                { event }
event       ::= "### " <last segment of its path> { clause }
description ::= <one paragraph>
clause      ::= <word> ":" item { item }
statements  ::= "Statements:" item { item }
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
  required, and `statements`.
- `event` is only in `ui.md`.
- In a path, each name is its slug: lowercase, without accents, spaces
  to hyphens, other characters dropped, and a tag without its `!`.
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

## Well-formedness

The conditions on every document. Each has the name of its check, which starts
the findings of `check.py`.

### [documents]

- The top level has `security.md`, and `common` has `technical.md`.
- A document is a file or a folder of its kind, never both.

### [depends]

- Every domain and the top level declare `common`. `common` declares no
  domain, and cites none.
- A domain cites only itself and the domains it declares, never the top
  level. The top level cites any domain.
- Each domain declared exists, and the dependencies have no cycle.

### [form]

- No domain has the name of a document, e.g. `model` or `api-worker`:
  `/model/task` would have two readings.
- The title is the one that the path of the file gives; the top level has one
  name in all its titles.
- The clauses of a section are words of its document, in their order, then
  `Statements:`, each at most once, and followed by a list.
- A section has a clause, but for a part and for a state that stores
  nothing: a description may be all they have.
- A description is one paragraph, without a tag. The top-level `README.md` has
  one.
- There is no table, no code block outside a list, and no `##` named
  `General`. A `###` is an event, only in `ui.md`.
- A document with only its anonymous section has no `##`; neither has a
  file of a folder of one kind, which is one section, but for the events of
  `_ui/`.

### [paths]

- Every path cited resolves.
- A tag is defined once in its section, or under its event in `ui.md`. The
  heading of an event counts as a tag of its page, dialog or component.
- Several tags share a line only in an interface.

### [names]

- A type or an operation has its name written the same way in every
  document.

### [local-names]

- A local name stands in backticks or inside the quotes of a displayed text.

### [definitions]

- A definition is a tag, then its signature, under the same name.
- Its name is unique among its domain and those it depends on.
- A call names a definition of its domain or of those it depends on, at the
  top level one of any domain, and gives each argument.
- No name is in bold.

### [not-testable]

- No statement keeps `(not testable)`, the mark of Dev43 4.11: a `!` tag
  replaces it.

### [unchecked]

A script could decide these, but `check.py` does not yet:

- The top level declares every domain.
- The top-level `README.md` has `Non-goals:`.
- `Documents:` lists each document or folder of its domain.
- A folder of one kind, but `_design/`, has a `README.md`, and its `Sections:`
  lists each of its files.
- An item of "any of:" or "all of:" carries no tag.

## Semantics

### What a statement binds

- **It always holds**, for the software as a whole, or in each instance of
  the part it is about, in whatever document and domain it is: no statement is
  the exception of another. An exception is in the statement itself, or in the
  name of its clause, `Default …:`.
- **Two statements that cannot both hold** are a defect of the
  specification. Neither wins: the human decides which one changes.
- **An example** binds as the rules it illustrates.
- **A path adds nothing**: it stands for the statement it cites, as
  written there.
- **The conditions of a list** are read in the order of the text, also when it
  is bulleted: one may rely on those above it, which hold in "all of:"
  and do not in "any of:".
- **A local name** stands for one value, within its case or its statement. The
  statement that introduces it says which.

### What a definition means

Taken as given: the values of each type, from
[model.md](model.md#values).

- A definition binds its name to a pure function: to each value of its
  arguments, it associates one value of its result type, the one its rule
  describes. It has no access to the state: what it reads is given in
  argument, so a reader sees at each use all that it depends on.
- A condition is a definition whose value is a `boolean`.
- An entity given in argument comes with its fields, and the entities these
  reach, as they are in the state where the call is read. When a field
  changes, a later call is given another argument.
- A call stands for the value of the function on its arguments. It is read in
  the state of the statement holding it, e.g. the state before the operation
  for a guard, the state after it for an answer of an interface.
- It is no action: it changes nothing, and the code need not contain a
  function of that name.
- It may call itself, directly or through others. Its value is then built from
  those on smaller arguments, starting from the cases without such a call.

### What silence means

By the two rules of Dev43, a choice is written when it matters: a competent
author could have chosen otherwise, and the human would care. What does not
matter is left open, unless the specification would not be closed without it.

What the specification does not say is one of three things:

- **A behavior nobody wrote**: the software does not have it. A change of
  the state, an answer, a display, a refusal or a call that no statement
  gives is a defect, even a useful one, e.g. an account locked after 5
  failed logins. If it is needed, it is a missing statement, and it is
  added to the specification first.
- **A detail of a behavior that is written**, e.g. the order of a list
  that gives none: it is free, and no test checks it. An agent that thinks
  it matters asks the human.
- **How the software is built**: it is free when easy to undo; costly to
  undo, it goes to the human, as
  [technical.md](technical.md#what-is-written-and-what-is-not) says.

Two things are no added behavior:

- what the platform does by itself, e.g. a 404 on an unknown address. An
  agent that thinks it matters asks the human, e.g. an error page in
  English in a French application;
- a protection against a common flaw of the stack, e.g. escaping what a
  page shows, as long as no one using the software as specified sees
  it.

In partial mode, silence on a zone not yet specified means nothing of
this: the existing behavior stays, and the zone is specified before it
changes.

### What the index binds

- **Its description** says who the software is for and which need it meets.
  Like any description, it gives no behavior; a rule it sums up agrees with its
  document. The agents judge by it what the human would care about, and a
  change that goes beyond it goes to the human.
- **`Non-goals:`** binds the agents, not the software, which already lacks
  what nobody wrote. An agent does not propose a non-goal, report it as
  missing, or prepare the code for it. Only the human lifts one, under
  supervision too.
- The non-goals of the top level hold in every domain.
- **`Depends on:`** lets the domain cite these domains. The top level may
  depend on every domain, and no domain depends on it; `common` is the other
  end: every domain and the top level depend on it, and it depends on none.

### Obligations

- No two statements contradict each other.
- [placement] Every statement is in its document and its domain:
  - what is true of the data in every state: the model;
  - what depends on a call, its conditions included: an operation;
  - how a call arrives, and what is answered or shown: an interface;
  - what no test observes: `technical.md`;
  - what concerns one domain: that domain;
  - what spans the domains, or names something of one for the whole software,
    e.g. the UI, the scenarios, the threat model: the top level;
  - what every domain shares and that names nothing of one of them: `common`.
    E.g. how the software is built, shared types, a component, how every
    dialog closes. Its interfaces hold for
    [those of every domain](interfaces.md#what-common-gives);
  - what only some domains use: a domain of its own, which they declare.
- [tags] Every statement of behavior has a tag. What is bound or declared, e.g.
  a route, a command, an input, a field, has none.
- [meaning] Every type, field and variant states its meaning, unless its name
  makes it obvious.
- [description] No description gives a behavior that no statement gives, or that
  one contradicts.
- [index] No statement gives a non-goal.

### Obligations of a definition

- [pure] Its rule names no input but its arguments, nor the state.
- [total] It has one value for all values of its arguments, i.e.
  those that meet the invariants of their types. When there may be none,
  its type is `optional`, or an argument takes a narrower type, e.g. a
  `/model/weight`, over 0, for a divisor.
- [well-defined] Each part of its rule has a value where it is
  read. The same holds for all that is read elsewhere, e.g. in an invariant, a
  guard or an effect. What may have none is read only under the condition that
  gives it one:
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
- [well-founded] Each call to itself, directly or through others, is on a
  strictly smaller argument, for an order in which one cannot go down forever.
  E.g. a parent is smaller than the folders it contains: the folders are
  finite, and an invariant says that none is its own ancestor.

  ```
  - [depth] `depth(folder: /model/folder): integer`:
    1. 0 when `folder.parent` is `none`;
    2. otherwise, 1 + `depth(folder.parent)`.
  ```
  An invariant that one of these four obligations relies on does not call the
  definition: each would rest on the other.

## Advice

- A description is there only when the name does not say enough.
- A non-goal is a need that a reader would expect otherwise.
- A document too large to read becomes a folder of one kind, once the human
  chooses it, on the agent's proposal.
- A value left open within limits is no definition, since it is not one value.
  A definition says whether a value fits, and the effect takes any such value:

  ```
  - [free-slug] `free-slug(slug: string, name: string, taken: set of string): boolean`:
    all of:
    - `slug` has 1 to 60 characters, ASCII letters, digits or `-`;
    - `slug` is not in `taken`;
    - `slug` starts with the first ASCII letter of `name`, if any.
  ```
