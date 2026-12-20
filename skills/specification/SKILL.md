---
name: specification
description: Dev43 Specification phase, the first phase of each increment. Use when the plan of the increment reaches the Specification phase. Produces the change of the specification, in docs/ or in docs_future/<feature>/.
---

# Specification

Load `dev43:core` first if it is not loaded.

Goal: a change of the specification for one increment, closed and
minimal, approved by the human: in `docs/`, or in `docs_future/<feature>/` for
the `specify-future` shape.

## Exploration

1. The plan set the scope. On a return from a later phase, keep the
   slug and amend the existing change. If the plan no longer fits,
   propose another (see `dev43:planning`).
2. Read the relevant parts of `docs/` and `docs_future/`, the code and
   tests, and the earlier decisions on the topic
   (`git log --grep=<keyword>`). Search the web or documents when the
   topic needs it.
3. Approach the subject gradually: the model first, then the
   operations, then the UI, then technical decisions if any.
4. Surface decisions. Keep to the subject of the plan: a subject
   that comes up beyond it is proposed as a backlog entry, and a
   scope that looks too big goes back to the plan.
5. Agree with the human on the name of a new domain, document or
   type.
6. Once the model and the operations of the change are agreed,
   compare the change with `security.md`. A new asset, actor, entry
   point or boundary brings the threats you propose, derived from the
   model and the operations; the catalogs of the field (STRIDE, OWASP)
   are for you to search with, never to copy. The human rules on
   each: mitigated or accepted. Ask in plain words: what an attacker
   gains, how likely it is, what the mitigation costs. `security.md`
   keeps only the decision.
7. When `performance.md` exists, a new section of `model.md` whose
   values the state holds with no maximum number gets its size: ask
   the human. A new page, run or call falls under the limit of its
   group, unless the human sets another.
8. If a point needs evidence, or the human wants to see something
   first, build a throwaway preview outside the repo (e.g. in a
   `git worktree`). Delete it when Exploration ends: it never enters a
   commit, and the real code comes in its phase.

An increment of a feature has its decisions settled by the future
specification: raise only what moving it into `docs/` reveals.

On the first increment of a project, or when the increment changes
the project's purpose, stack or conventions, read
[framing.md](framing.md), next to this skill, and follow it too. When the Shape is `specify-existing`, read
[existing.md](existing.md) and follow it too.

One point per message; raise only what you cannot settle with
confidence, and settle the rest yourself in Production (see
`dev43:core`, Exploration instructions).

When you have nothing left to raise, propose to end Exploration.

## Production

Work without interrupting. By shape:

- Most shapes: edit `docs/` in place. Rewrite the affected passages so
  they read as one document, and keep it minimal. Fix the patches of
  the features the change breaks, as [overlap] lists them (see
  [future.md](future.md)).
- An increment of a feature: `check.py integrate <feature>` applies
  its patch to `docs/` and deletes it; resolve any conflict marker or
  `.rej` file, keeping the decisions of both sides. In the outline,
  replace the increment's text by `<Name> done`, so that the numbers
  of the increments stay stable; an increment without a patch does
  only that, in its first phase. The last increment deletes `docs_future/<feature>/`,
  moving any open lesson and the points kept for the human to
  `docs_future/BACKLOG.md`.
- `specify-future`: write or update `docs_future/<feature>/`, in the form of
  [future.md](future.md); or delete it, for an abandoned feature.

Follow the Rules below: closed, then minimal, no reasons, a tag on
every statement of behavior. Mark the choices you
are unsure of.

Run the Verification checks and fix what fails. Then hand over with
the check results and the list of marks, with one line on each saying
why; or, where Verification has no gate, make the exit commit. In the
last phase, hand over for the final review instead (see `dev43:core`,
Final review).

## Rules

- The specification is closed: the model declares all the data, the
  operations settle every input in every state, the UI gives every
  operation a trigger and every outcome a display. Tests and code are
  derived from it without a question to the human.
- Write the minimum, by the silver rule: a value the human does not
  care about is left free, and said so. Everything else is derived by
  agents, in tests and code.
- State each statement of behavior as an outcome observable over the
  specified domain; an absence only when a test can observe it.
- State the steps of a computation only when the human would look at
  a result and object to it; otherwise state the properties of the
  result.
- An example only where a statement is ambiguous without it, after
  the rules it illustrates.
- Give reasons in your hand-over message.
- Every future version stays applicable to `docs/`: a commit that
  changes `docs/` updates the future versions it breaks.
- In partial mode:
  - an increment may change existing behavior only where `docs/`
    specifies it. To change other existing behavior, first specify its
    zone in a `specify-existing` increment;
  - `model.md` holds only what the specified zones use;
  - only the human sets the mode to `complete`, once no `unspecified`
    case is left.

## Layout

What each document means is in `dev43:core`, How to read
specification; here is how to write it.

- Documents, each only when needed; `technical.md` and `security.md`
  always. What each holds, and what its tags mark:
  - `README.md`: the purpose, the non-goals, the index of the
    documents; no tags;
  - `technical.md`: the stack, the architecture, the conventions,
    the tests; untagged, except a rule checked in review and not by a test,
    tagged `!`, e.g. `[!atomic]`;
  - `security.md`: the threat model; tags for threats;
  - `performance.md`, optional: sizes and response times; tags for
    response times;
  - `model.md`: all the data, types, invariants; tags for invariants
    and definitions;
  - `operations.md`: guards, effects, results; tags for cases and
    definitions;
  - `migrations.md`: changes of stored data of an earlier form; tags
    for cases;
  - `ui.md`: the elements of each page, and the events that change
    them; tags for elements, events and outcomes;
  - `api.md`: calls into the software; tags for answers;
  - `outbound.md`: calls the software makes; tags for requests and
    answers;
  - `contents.md`: the communication goals of the texts; no tags;
  - `design.md` or `_design/`: look rules, mockups; no tags;
  - `scenarios.md`: documented end-to-end tests; no tags: a test
    cites a scenario by its section path.
- `README.md`, in each domain and at the top level; `Purpose:` and
  `Non-goals:` always at the top level, in a domain only when needed:
  - `Purpose:`: what the software, or the domain, is for.
  - `Non-goals:`: what it is not for, a capability it lacks included.
  - `Depends on:`: one domain per item, its path linked to its
    `README.md`, then its role: `- [/time](../time/README.md):
    instants and dates.` The top level depends on every domain: the
    list is the index of the domains.
  - `Documents:`: one document or folder per item, linked, then its
    role.
- A folder of one kind of document starts with `_`; a domain folder
  does not. Any document may be one, as Every document, below, says.
- `model.md`, `operations.md`, `migrations.md`, the interfaces,
  `ui.md`, `api.md`, `outbound.md`, `technical.md`, `security.md`,
  `performance.md`, `contents.md`, `design.md` and `scenarios.md`:
  their own subsections, below.

For the form of a whole specification, read the one matching the
project's UI, next to this skill: [cli.md](cli.md) for a command line,
[web.md](web.md) for a web application.

### Every document

- The top level holds what spans the domains, e.g. the UI, the
  scenarios, the threat model. What several domains use, e.g. shared
  types, is a domain of its own, which they depend on.
- One title, `# <domain>: <role>`. The domain is the folder's domain,
  e.g. `Accounts`; at the top level, the software's name. The role is
  the file name: `model` for `model.md`, `index` for a `README.md`; in
  a folder of one kind, the section's name.
- Each `##` is one subject: a type, an operation, a page, a call, a
  boundary, a text, a scenario. A type or an operation has the same
  name in every document. No `##` is named `General`.
- There are no `###` headings and no tables.
- Folders of one kind: a large document is a folder in place of its
  file, `_<kind>/` for `<kind>.md`, once the human chooses it, on the
  agent's proposal. Each file of the folder is titled
  `# <domain>: <section>`, `general.md` `# <domain>: general`. A file
  holds no `##`. Its `README.md`, titled `# <domain>: <kind> index`,
  is the map of its sections: `Sections:`, one file per item, linked.
- Tags and paths:
  - A tag is on every statement of behavior, in the project's
    language, accents included: `[générée]`. Where its document says
    so, a tag nested under a tagged item is unique under it.
  - A technical statement may carry a `!` tag, so that a document can
    cite it.
  - The items of "any of:" or "all of:" carry no tag, since the
    statement above them carries it: an item citing a tag gives its
    path, e.g. `- ./save-click/renamed`.
  - Bindings (route, call, command), inputs and fields carry no tag;
    definitions do, and are tested like any tag.
  - Tests cite paths in a comment; documents cite them as plain text.
- Clauses:
  - A section, anonymous or not, holds only clauses. A clause is its
    word on its own line, then a list: `Inputs:`, then
    ``- `visitor: /accounts/model/visitor` ``. A clause of one value
    is still a list. The words of each document are in its rules, in
    their order, each at most once per section.
  - `Statements:` is the generic clause, in any section of any
    document, at any place in it: what no other clause fits, tagged
    or not.
  - One clause per line: a condition, then its outcome. A compound
    condition is a list, "any of:" or "all of:".
- Lists: numbered for the cases of an operation, read in order; the
  keys of a sort; the elements of a page, in display order. Bulleted
  for fields, inputs, invariants, definitions, the conditions of "any
  of:" or "all of:". The lines that continue an item are indented. A
  nested list stays nested: the outcomes of an event, the ruling of a
  threat.
- Keywords are in English: the clause words, e.g. `Cases:`, and
  `When`, `Otherwise`, `Effect:`, `Result:`, `free`, `unspecified`,
  `applies`. The content is in the project's language.
- Local names: `<word>`, in backticks, or inside the quotes of a
  displayed text.
- Definitions: a tag, then its signature, under the same name:
  ``- [expired] `expired(session: /model/session, t: time): boolean`: …``
  - Its rule names no input and no state but its arguments. It has a
    value for all of them: its type is `optional` when there may be
    none. One by keys nests one item per key: ``  - `eu`: 5 €;``.
  - A use is a call, alone in its backticks, giving each argument:
    ``When not `expired(visitor.session, now)`.``
  - A field of the state is reached from the name of the state's
    section, in lower case: `state.tasks` at the top level,
    `accounts.users` in a domain. An answer of an interface reads the
    state after its operation.
  - Its name is unique among its domain and the domains it depends
    on. A document calls the definitions of these; at the top level,
    of any domain.
  - A value left open within limits is no definition: a definition
    says whether a value fits, and the effect takes any such value,
    e.g. any `<slug>` such that `free-slug(<slug>, name, state.slugs)`.

### model.md

All the data, and only the data. The state of a domain, when it
stores anything, is one type: everything the domain stores. It is the
first section, named after the domain; at the top level, `State`. A
type outside that state, e.g. the result of an operation, is data
too.

The properties of `model.md` are invariants: true of every value, in
every state. A property of one operation, e.g. which values it
returns, is in its cases.

Each section defines a type, in clauses, in this order, each only
when needed: `Meaning:`; its body, one of four shapes; `Invariants:`;
`Definitions:`. A type, a field or a variant states its meaning,
unless its name makes it obvious: then `Meaning:` is left out, and a
field's line ends after its type. The anonymous section holds only
`Statements:`, when needed. The four shapes:

- a product, made of fields: `Fields:`, then
  `` - `<field>: <type>`, <meaning>. ``;
- an entity, a product with an identity of its own: `Entity:`, then
  its fields;
- a sum, one of its variants: `One of:`, then
  `` - `<variant>`, <meaning>. `` or
  `` - `<variant>: <type>`, <meaning>. ``;
- a subset of another type, by its invariants: `Subset of:`, then
  `` - `<type>` ``.

```
## Email

Meaning:
- An email address.

Subset of:
- `string`

Invariants:
- [form] One `@`, at most 254 characters, trimmed, in lower case.

Definitions:
- [normal-email] `normal-email(text: string): string`: `text` trimmed
  and in lower case.
- [office-email] `office-email(email: /accounts/model/email): boolean`:
  `email` ends in `@example.org`.
```

- A type is one of: the path of a section of `model.md`; a base type,
  `integer`, `decimal`, `string`, `boolean`, `date`, `time`, a point
  in time; an
  enumeration, `one of a, b, c`; or built from another type,
  `optional T`, `set of T`, `list of T`, `map from T to U`.
- A variant of a sum is a name, with a type when it carries data; a
  product variant has a section of its own. `one of a, b, c` is the
  short form of a sum whose variants carry nothing.
- A variant has no tag: a test of the values of a sum cites its
  section, e.g. `/model/language`.
- An entity's fields are under `Entity:`. It has an identity of its own:
  two entities with the same fields are still two. It is held in the
  state type of its domain; any other field typed as an entity refers
  to one held there.
- A reference names an entity of the state; with `optional`, it may
  name none. Deleting an entity leaves no reference to it: an
  optional reference to it names none. It reaches an entity of its domain, or of a domain it
  depends on. An input typed as an entity may name none: a case of
  the operation covers it.
- An invariant holds in every state and reads on one state alone. The
  invariants of a type are its validity: a value breaking one is not
  of the type.
- A condition shared by several operations is a definition of
  `model.md`, which their guards name.

### operations.md

How the state changes, and what each call gets back. An operation
takes inputs, and its cases settle every input in every state: each
case is a guard, an effect on the state, a result.

An operation holds however it is called: the interfaces run it, give
its inputs, and hold no condition on the model. Nothing reaches the
state but through an operation, or a migration of stored data
(`migrations.md`).

```
Initial state:
- [<tag>] <State before the first operation.>

## <Operation>

Purpose:
- <Purpose, only if unclear.>

Extends:
- <operation>

Inputs:
- `<name>: <type>`

Definitions:
- [<name>] `<name>(<argument>: <type>, ...): <type>`: <rule>.

Cases:
1. [<tag>] When <condition>.
2. [<tag>]
   - When any of:
     - <condition>;
     - <condition>.
   - Result: `<name>: <type>`, <value>.
3. [<tag>] Otherwise:
   - Effect: <change of the state>.
   - Result: `<name>: <type>`, <value>.
```

An operation with one case:

```
Cases:
- [<tag>] Effect: <change of the state>.
```

- `Initial state:` is in the anonymous section, when the domain
  stores anything; `Statements:` may follow it. Its tags have the
  segment `general`: `/operations/general/<tag>`.
- An operation's clauses are in this order: `Purpose:`, `Extends:`,
  `Inputs:`, `Definitions:`, `Cases:`; each but `Cases:` only when
  needed.

Cases:

- A case is a guarded command: a guard, an effect, a result. The
  result varies from case to case.
- Cases are numbered, read in order: each guard includes "and none
  above holds". The last one is `Otherwise:`, so that every call has a
  case.
- An operation with one case writes it unnumbered, without a guard.
- A guard of one condition is on the case's line:
  `When <condition>:` when items follow, `When <condition>.`
  otherwise.
  A guard of several is the case's first item, `- When all of:` or
  `- When any of:`, its conditions under it.
- A case has one tag: its conditions share it. Each condition that
  changes the effect, the result or the interfaces' answer makes a
  case of its own. Within a case, the effect and the result apply
  whole, whenever its guard holds.
- `Effect:` changes the state, one line each when several, as its
  items. A case without it changes nothing.
  It changes only the state of its domain; what it does not name
  stays as it was. Another domain's state changes by an operation of
  that domain: the case runs it, from a domain depending on that one;
  a domain depending on the case's one extends the case's operation.
- `Result:` gives values back, each typed like an input, one line
  each when several. A case without it returns nothing.
- An effect or a result may be any value such that a condition holds,
  e.g. `an id no card has`, or any `<slug>` such that
  `free-slug(<slug>, name, state.slugs)`: the human does not care
  which. Some value meets the condition whenever the case applies.
  Its test accepts every such value.
- `Effect: free.` and `Result: free.` are the widest: any change
  keeping the invariants, any result.
- In partial mode, a case the human leaves open says `unspecified`
  in place of its effect and its result, whole: no test cites it,
  and the code keeps its existing behavior there. A guard on the
  case's line ends with `: unspecified.`, e.g.
  ``2. [above-999] When `number` is above 999: unspecified.``, or
  `Otherwise: unspecified.`; after a compound guard, the last item
  is `- Unspecified.`
- `unspecified` is no decision: `free` allows any change keeping the
  invariants, `unspecified` keeps the existing behavior, unchecked
  against the invariants. To change it, specify it first.
- The effect and the result read the state before; a new thing may
  take a local name, e.g. `<session>`.

A compound guard, in a domain with no state:

```
## Quote

Inputs:
- `parcel: /model/parcel`
- `to: /model/country`
- `service: /model/service`

Cases:
1. [too-heavy] When `parcel` is a box or a tube over 30 kg.
2. [no-express]
   - When all of:
     - `service` is `express`;
     - any of:
       - `parcel` is a letter;
       - `zone(to)` is `world`.
3. [quoted] Otherwise:
   - Result:
     - `price: /model/price`, `price(parcel, zone(to), service)`;
     - `days: integer`, `delivery-days(zone(to), service)`.
```

`zone`, `price` and `delivery-days` are definitions of its `model.md`.

Definitions:

- The rules of every definition are in
  the shared rules of `dev43:core`.
- A condition shared by several operations is a definition of
  `model.md`, which their guards name.

Concurrency:

- An operation is atomic: calls at the same time act as if one after
  the other, in some order. `technical.md` says how the code ensures
  it; review checks it, unless a test level covers it.
- The last write wins, unless the human cares: then the operation
  takes the version seen as an input, and a case of its own covers
  an item changed since.

Security:

- An operation an actor of `security.md` reaches across a boundary
  has a case saying who may run it, its own or inherited by an
  extension: ``[owner] When the item is not the user's.``
- A mitigation shared by several operations is an operation they
  extend; the threat cites its case.

Running an operation:

An effect shared by several operations is an operation of its own,
which keeps the invariants alone. An `Effect:` line runs it:
`Effect: runs /core/operations/give-name with member, name.`

- It stands for the effect of the case of that operation its inputs
  select.
- It runs in parallel with the other effects of the case: all read
  the state before, and change different data.
- Its inputs may name a new thing of the case, e.g. `<account>`: the
  run reads the state before, where that thing is not yet.
- Its result is not used.

```
- Effect:
  - a new account `<account>` with `email`;
  - runs /accounts/operations/start-session with `<account>`, `now`.
```

Extension:

An extension is declared by `Extends:`, the path of the operation
it extends. It is a refinement
of the operation it extends. Every operation can be extended, and
each one is a specification: tests cite its cases, run through any
operation extending it.

- An extension is explicit: it names its inputs again, each with its
  inherited type or a wider one, and lists every inherited case, in
  order. A listed case cites the one stating it:
  `[<tag>] <path> applies.`
- To add to a case: `[<tag>] <path> applies, and:`, then the
  `Effect:` it adds. It changes only the state of its own domain,
  outside the frame of that case.
- An inherited `unspecified` case is listed with `applies.`: no
  extension adds to it or replaces it.

Same-name extension:

The same operation, completed by another domain: a shared event, as
in Event-B composition, each domain acting on its own state.

- It is in a domain depending on the one of the operation it extends.
- It adds to the effects of the inherited cases, on its own domain's
  state alone, and never a case, e.g. deleting a user also deletes
  their tasks. A new case goes in a new-name extension.
- It keeps the invariants linking the two domains.
- An interface runs the operation by the path of the operation it
  extends; its same-name extensions run with it.

```
## Delete account

Extends:
- /accounts/operations/delete-account

Inputs:
- `visitor: /accounts/model/visitor`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [deleted] /accounts/operations/delete-account/deleted applies, and:
   - Effect: the bookings of `visitor.session.user` are
     deleted.
```

New-name extension:

A new operation, derived from the one it extends: a split event, as
in Event-B, refining its free case.

- It starts with the inherited cases; its own cases follow them and
  take the place of an inherited free case. Its cases read in order
  for every value, the inherited ones first.
- It restricts an input by a case with no effect.
- It may add an input or a result: for every value of a new input, it
  refines the operation it extends. Only its own cases read a new
  input.
- A new case has a tag different from every inherited one.

```
## Item request

Extends:
- /accounts/operations/signed-in-request

Inputs:
- `visitor: /accounts/model/visitor`
- `id: /boards/model/item`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [unknown] When no item has `id`.
3. [owner] When the item is not the user's.
4. [other] Otherwise:
   - Effect: free.
   - Result: free.

## Rename

Extends:
- /boards/operations/item-request

Inputs:
- `visitor: /accounts/model/visitor`
- `id: /boards/model/item`
- `title: /boards/model/title`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [unknown] /boards/operations/item-request/unknown applies.
3. [owner] /boards/operations/item-request/owner applies.
4. [renamed] Otherwise:
   - Effect: the item has `title`.
   - Result: `item: /boards/model/item`, that item, with `title`.
```

### migrations.md

How stored data of an earlier form reaches the current model. A
migration reads data of a model that no longer exists: it states that
form, as a difference, and the change that brings the data to the
model it was written for.

```
## <Change>

After:
- <path>

Earlier:
- <how the stored data differs from the model>

Cases:
1. [<tag>] When <condition on the stored data>:
   - Effect: <change of the stored data>.
2. [<tag>] Otherwise:
   - Effect: <change of the stored data>.
```

A migration with one case:

```
Cases:
- [<tag>] Effect: <change of the stored data>.
```

- One `##` section per migration, named after the change, e.g.
  `## Name lines`.
- `After:`, `Earlier:`, then `Cases:`, in this order; `After:` only
  when needed.

Where it lives:

- In the folder of the `model.md` whose stored data it changes, only
  when that domain has a migration.
- A migration changes only the stored data of its domain.

After:

- `After:` cites the migrations that run before this one, one per
  item; without
  it, the migration depends on none.
- It cites migrations of its domain or of a domain its domain depends
  on.
- The migrations form a DAG: no cycle. Their order is free beyond
  what `After:` states; the order of the sections carries none.

Earlier:

- Every migration has its `Earlier:`.
- `Earlier:` states, one difference per item, only how the stored data differs from the model
  the migration was written for; all it does not name is that model.
- A field, a type or a value that model no longer has is declared
  there with its type:

  ```
  Earlier:
  - users have `email_verified_at`, a time or none.
  ```
- A rename is a migration:

  ```
  Earlier:
  - sessions name `shared` as `public`.
  ```

Cases:

- The cases follow the rules of `operations.md`: numbered, read in
  order, the last one `Otherwise:`; one case unnumbered, without a
  guard; a case without `Effect:` changes nothing. No `Result:`.
- The effects read the stored data before the migration. A step that
  reads what another leaves is a migration of its own, `After:` it.
- A case reads `now`, the time the migration runs, when it needs it.
- A migration has no inputs and no result. It runs once on each
  stored data, before any operation; `technical.md` says how, e.g.
  Alembic migrations at start.

A web application where associations plan the shifts of their
members:

```
# Core: migrations

## Name trim

Earlier:
- names may have blank characters at their ends.

Cases:
- [trimmed] Effect: each association's name becomes its trimmed form.

## Name lines

After:
- /core/migrations/name-trim

Earlier:
- names may hold line breaks.

Cases:
- [lines] Effect: each association's name has each run of blank
  characters holding a line break replaced by one space, or becomes
  its slug when that leaves it blank.

## Session sharing

Earlier:
- sessions have no `shared` nor `created_at`.

Cases:
- [existing] Effect: each session is not shared, and created `now`.
```

Frozen:

- A released migration is never edited: a mistake in it is fixed by
  a new migration.
- Its model is the one of the change that adds it, in the history; a
  later change of the model leaves it as written.

Coverage:

- One test per case, citing its path, e.g.
  `/core/migrations/name-lines/lines`: it writes stored data of the
  earlier form directly, runs the migration, and checks the state
  after it.
- The tests of a released migration are frozen with it.

Soundness:

In the change that adds it:

- every state meeting the invariants of the earlier form, the model
  changed by `Earlier:`, becomes one meeting the invariants of the
  model;
- every value it reads is declared in `model.md` or in `Earlier:`.

A change of the state, a type or an invariant within it, that a
released state may break has its migration.

### The interfaces

The interfaces say how information and actions flow between the
software and the outside: `ui.md`, `api.md`, `outbound.md`.

- An interface cites operations; an operation never cites an
  interface.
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
- An input may come from a fetch of `outbound.md`, made once the
  types of the other inputs are checked. A failed fetch reaches no
  operation: the interface says what it answers.
- Serving a static page or asset runs no operation. In `ui.md`, the
  route of a page says it; in `api.md`, a static file something
  outside relies on is a tagged line.
- The part that runs an operation holds only its binding and one
  line per case of the operation, its tag naming the case, also when
  two say the same: its tags name exactly the cases, and the reserved
  tags of its document. In the anonymous section, the answer to an
  inherited case holds for every operation inheriting it, in place of
  its line.
- The line of an `unspecified` case says `Unspecified.`
- An interface does not restate what the model and the operations
  say, e.g. that a chosen value stays until changed.

### ui.md

What a person sees and does: the pages, their elements, and the
events that change them or run an operation. It follows the rules of
the interfaces, above.

`ui.md` or `_ui/` comes before `design.md` or `_design/`: it gives the
structure of the screen, and the mockups are drawn from it.

```
Inputs:
- `<input>`: <what every run gives it, e.g. the visitor of this
  browser>.

Statements:
- [<tag>] <A mapping by type, e.g. what a value kept by the browser
  that is not of its type is read as.>

Outcomes:
- [<case>] <Outcome of an inherited case, for every page.>

## Page <name>

Route:
- `<route>`

Text:
- /contents/<text>

View:
1. [<tag>] <Element>: <what it shows>; initially <its value>.
   1. [<tag>] <Element inside it.>
2. [<tag>] <Element>: <what it follows>, <if not always>.
3. [<tag>] <Control> "<label>".
4. [<tag>] Dialog <name> or Component <name>, closed.
5. [<tag>] <Element>: text /contents/<text>.

Statements:
- [<tag>] <Rule on those elements.>

Events:
- [<tag>] On arrival:
  - <change, or run>

- [<control>-<action>] On <action> on ./<control>:
  - runs <operation> with `<input>` from <source>

  Outcomes:
  - [invalid-<input>]
    - <change>
  - [<case>]
    - <change>
  - [no-answer]
    - <change>

- [<tag>] On any of:
  - arrival
  - start
  - every <duration>
  - close of ./<dialog>
  - <outcome>

  Does:
  - <change, or run>
```

Sections:

- The anonymous section, when needed, holds `Inputs:`, `Statements:`
  and `Outcomes:`, in this order. Then one section per page, dialog
  or component, named after its kind, then its name: `Page <name>`,
  `Dialog <name>` or `Component <name>`.
- A page starts with `Route:`; a dialog or a component with `Given:`,
  its values, when it has some.
- Its clauses are in this order, each only when needed: `Route:` or
  `Given:`, `Text:`, `View:`, `Statements:`, `Events:`.
- `View:` holds its elements, `Statements:` the rules on them,
  `Events:` its events. Elements and events share the tags of their
  section: a path is `./<tag>` for an element or an event,
  `./<event>/<outcome>` for an outcome.

View:

- The elements are a numbered tree in display order: top to bottom,
  then left to right; nesting follows the screen. The rules on them
  are under `Statements:`, a bulleted list.
- An element is tagged when a test, a rule or an event points at
  it. Its tag is unique in its section, and its path is `./<tag>`,
  also when nested.
- Every value shown is a given value, a value of the route, a result
  of an operation, or a definition of those.
- A page's document title, when the human cares, is its first
  element.
- An element states one of:
  - its initial value, e.g. `initially empty`, `initially hidden`;
  - what it follows, always up to date: its data, the clock or
    another element, e.g. `if not started`, `the day of the last
    ./show/day`; across pages when it says so, e.g. `the track of
    the last /ui/page-album/play-click/playing, across pages`.
- A component is a part held by several sections, e.g. a header. The
  element holding it names it, with its values.

Events:

- An event's tag is the tag of its control then its action when an
  action on a control triggers it, e.g. `[save-click]`,
  `[title-escape]`, and else names what it does, e.g. `[show]`.
- An event states its trigger on its line, `On <trigger>:`, then
  what it does, one item each. With several triggers, it says
  `On any of:`, one item each, then `Does:` before what it does.
- A trigger is one of:
  - `arrival`: arrival on the page, directly by its route or from
    another page;
  - `start`: the first arrival of a run of the UI, e.g. opening it
    in a browser tab or reloading it; it fires once per run, in every
    section then on display;
  - `every <duration>`: a timer;
  - an action on a control, `<action> on <element>`, named by the
    project, e.g. `click on ./save`, `change of ./from`,
    `escape on ./dialog`;
  - an event a component raises, `<event> from <element>`, the
    element holding the component, e.g. `submit from ./form`;
  - a dialog closing, `close of <element>`, the element holding the
    dialog;
  - a follow-up, an outcome by its path, e.g.
    `./save-click/renamed` in its section,
    `/ui/dialog-rename/save-click/renamed` in another.
- An event does any of, in order:
  - changes elements of its section;
  - runs an operation: `runs <operation>`;
  - raises an event to the section holding its component, with
    values: `raises submit with ./login, ./password`;
  - opens a dialog, given values;
  - closes its dialog;
  - goes to a page.
- An item of what an event does carries no punctuation at its end.
- An event that runs an operation lists its outcomes after
  `Outcomes:`, each tagged, then what it does, one item each. An
  outcome's tag is unique under its event, and its path follows it:
  `./<event>/<outcome>`.
- An outcome runs no operation: a follow-up does.
- An event changes only the elements it names. Every other element
  keeps what it shows, also while a run waits for its answer;
  undoing a change takes an event of its own.
- Arriving on a page or opening a dialog starts its elements from
  their initial values. Typing in a field changes only that field.
- An event changes only what is on display. A condition on the
  model, a change of it, or a computed input belongs to an operation.
  An input read from what an element shows is not computed, e.g. the
  language a button is for.

Running an operation:

- An input takes, by its name, an element, a given value, a value of
  the route or a value its event raises, or else what `Inputs:` of
  the anonymous section gives. Any other input is bound in the run,
  `runs <operation> with `<input>` from <source>`, the inputs
  separated by commas, in place of `Inputs:`. A source may be a fetch of `outbound.md`.
- Each case of the operation has its outcome, also when two say the
  same, unless `Outcomes:` of the anonymous section answers it.
- Two outcomes are not cases, and their tags are reserved:
  - `invalid-<input>`: the source of that input holds a value not of
    its type, e.g. a text field for a `/model/login`; the operation
    does not run. The inputs are checked in the order of `Inputs:`,
    and the first that fails gives the outcome. It is required for
    every input whose source can hold a value outside its type.
  - `no-answer`: the run gets no answer naming a case, e.g. a network
    failure, a server error, a failed fetch, or no answer within a
    delay. It is required for every run that crosses a network, as
    `technical.md` says.
- The outcome tags of a run are exactly its case tags, `no-answer`,
  and `invalid-<input>` for inputs of the operation.

A page and its dialog:

```
## Page Board

Route:
- `/boards/<id>`

View:
1. [title] The board's title of the last ./show/shown; empty before
   it.
2. [items] Its items, in order.
   1. [item] An item: its title.
      1. [rename] Button "Rename".
3. [message] Initially hidden.
4. [dialog] Dialog Rename, closed.

Events:
- [show] On any of:
  - arrival
  - close of ./dialog

  Does:
  - runs /boards/operations/show-board

  Outcomes:
  - [unknown]
    - ./message shows "This board no longer exists."
  - [shown]
    - ./title and ./items show its result
  - [no-answer]
    - ./message shows "The board cannot be shown now."

- [rename-click] On click on a ./rename:
  - opens ./dialog with its item

## Dialog Rename

Given:
- `item: /boards/model/item`

View:
1. [title] Text field for a title; initially the item's title.
2. [message] Initially hidden.
3. [save] Button "Save".
4. [cancel] Button "Cancel".

Events:
- [save-click] On click on ./save:
  - runs /boards/operations/rename with `id` from `item`

  Outcomes:
  - [invalid-title]
    - ./message shows "A title is not empty."
  - [unknown]
    - ./message shows "This item was deleted."
    - ./save disabled
  - [owner]
    - ./message shows "This item is no longer yours."
    - ./save disabled
  - [renamed]
    - closes
  - [no-answer]
    - ./message shows "Not saved, try again."

- [cancel-click] On click on ./cancel:
  - closes
```

The case `unauthenticated` of both runs is answered once, under
`Outcomes:` of the anonymous section.

Where the UI lives:

- The project chooses: one `ui.md` per domain when its domains have
  screens of their own, or one top-level `ui.md`. A component held
  across domains goes in the top-level one.
- `_ui/README.md`, the map of a large UI, lists under `Sections:`
  the pages, under each the dialogs it opens, then the components.

### api.md

The calls into the software: by another software, a person at a
command line, or the system itself at a time or on an event. It
follows the rules of the interfaces, above.

A web application's server is reachable by anyone, not only by its
pages: its routes are calls of `api.md`, also those only its pages
make.

```
Inputs:
- `<input>`: <what every call gives it, e.g. the visitor of this
  browser>.

Statements:
- [<tag>] <What holds for every answer, e.g. its format.>
- [<tag>] <A call that reaches no operation, e.g. an input not of its
  type, and its answer.>
- [<tag>] <A static file something outside relies on, e.g.
  `/robots.txt`.>

Answers:
- [<case>] <Answer to an inherited case, for every call.>

## <Call>

Call:
- `<method> <route>` with `<body>`, or `<command> <arguments>`

Runs:
- <operation>

With:
- `<input>`: <source>

Answers:
- [<case>] <Status and body, or output and exit code.>

## <Call by the system>

Trigger:
- [<tag>] <When or on what event.>

Runs:
- <operation>

Answers:
- [<case>] <What the system gets back, e.g. an exit code.>
```

Sections:

- The anonymous section, when needed, holds `Inputs:`, `Statements:`
  and `Answers:`, in this order. Then one section per call, with a
  name of its own. A call that is the only one running its operation
  takes the operation's name.
- Two calls running the same operation, e.g. by HTTP and by a
  command line, are two sections, each tested on its own.
- A call's clauses are in this order: `Call:` or `Trigger:`, `Runs:`,
  `With:` when needed, `Answers:`.
- `Call:` is its binding: what the caller sends.
- A call by the system has `Trigger:` in place of `Call:`, its one
  item tagged. A trigger may be an answer of `outbound.md`, by its
  path: `- [paid] On /outbound/payment/accepted.`. Its answers give
  what the system gets back, e.g. an exit code the scheduler reads to
  retry.

Answers:

- An item of `Answers:` gives the answer to its case: a status and a body, or an
  output and an exit code.
- It cites the values of the result by their names, e.g.
  `` 201 with `{"login": "<login>"}` ``.
- `api.md` has no reserved tags: a call that reaches no operation is
  answered under `Statements:` of the anonymous section, also a call
  whose fetch fails.

Running an operation:

- An input takes, by its name, a value of the route, of the body, of
  the arguments or of the answer of `outbound.md` that triggers the
  call, or else what `Inputs:` of the anonymous section gives. Any
  other input is listed under `With:`, one per item, `` `<input>`:
  <source>``, e.g.
  `` `rate`: from /outbound/exchange-rate with `currency` ``.

An anonymous section, a call and a call by the system:

```
Inputs:
- `visitor`: the visitor of the browser, by its session cookie.
- `now`: the server's clock when the call arrives.

Statements:
- The pages call the server; JSON in answer.
- [malformed] A call with an input missing or not of its type: 422;
  no operation runs.
- [unfetched] A call whose fetch fails: 503, error `unavailable`; no
  operation runs.
- [error] An answer naming an error reads `{"error": "<error>"}`.

Answers:
- [unauthenticated] 401, error `signed-out`.

## Rename

Call:
- `PATCH /api/items/<id>` with `{"title": "Groceries"}`

Runs:
- /boards/operations/rename

Answers:
- [unknown] 404, error `unknown`.
- [owner] 403, error `not-yours`.
- [renamed] 200 with `item`: `{"id": "<id>", "title": "<title>"}`.

## Clean up sessions

Trigger:
- [nightly] Every day at 03:00.

Runs:
- /accounts/operations/clean-up

Answers:
- [cleaned] Exit code 0.
```

Where the API lives:

- The project chooses: one `api.md` per domain when its domains have
  calls of their own, or one top-level `api.md`.
- `_api/README.md`, the map of a large API, lists the calls under
  `Sections:`.

### outbound.md

The calls the software makes: an email, a third-party API, a part
with its own specification, a file. It follows the rules of
the interfaces, above.

A call is one of:

- a send: after a case of an operation, it carries the change out;
- a fetch: an interface makes it before running an operation, and its
  answer is an input of that operation.

`outbound.md` runs no operation. An answer that changes the state
runs one through `api.md`, as a call by the system.

```
Statements:
- [<tag>] <Delivery of the sends, e.g. at least once.>
- [<tag>] <What holds for every call, e.g. its delay.>

## <What is sent>

After:
- <case>

Request:
- [<tag>] <Channel, recipient, format, text of `contents.md`.>

Answers:
- [<tag>] <An answer, and what the software does on it.>
- [<tag>] <Its failure: retried, dropped.>

## <What is fetched>

For:
- `<value>`: a <type>.

Request:
- [<tag>] <Request.>

Answers:
- [<tag>] <An answer: yields <value>.>
- [<tag>] <Its failure: fails.>
```

Sections:

- The anonymous section, when needed, holds `Statements:`. Then one
  section per call, named after what it sends or fetches.
- A send starts with `After:`, the paths of the cases of operations
  it follows, one per item.
- A fetch starts with `For:`, each value the calling interface gives,
  with its type; a fetch needing none has no `For:`.
- Then `Request:`, its one tagged item, then `Answers:`, one tagged
  item per answer, its failure last.

Sends:

- A send leaves once the change of its case is stored, and reads the
  inputs, the result and the state after that change.
- Its request gives the channel, the recipient and the format, and
  cites the text of `contents.md` it sends.
- Its failure leaves the change of its case.
- Every send has a failure answer: any answer it does not expect, or
  none within a delay, and what the software does then, e.g. retried
  3 times, then dropped.
- The anonymous section says how the sends are delivered: at least
  once, surviving a stop of the software, or at most once. A send may
  differ by a statement of its own, under `Statements:`, e.g.
  `[!delivery] At most once.`
- The delivery is tagged `!`, checked in review, unless the project
  tests it, e.g. by stopping the software between the change and the
  send.

Fetches:

- An interface fetches after checking the types of its inputs, then
  runs its operation with the answer.
- It binds the fetch as the source of an input, by its path, with the
  values of its `For:`:
  `` `rate`: from /outbound/exchange-rate with `currency` ``.
- An answer yields a value of the input's type, or fails. An answer
  meaning no value, e.g. no rate for that currency, yields one when
  the type allows it; the operation decides on it by a guard.
- Every fetch has a failure answer: any answer it cannot read as a
  value, or none within a delay.
- A failed fetch reaches no operation; the calling interface answers
  it as it answers a call that reaches no operation.
- An answer may end with `cached <duration>`: for that long, a fetch
  with the same values of its `For:` yields the same value and sends
  no request.

Answers:

- An answer that changes the state is the trigger of a call by the
  system in `api.md`, by its path. It names the values it carries,
  e.g. ``[accepted] An answer 200 with `payment`: sent.``; an input
  of the operation takes one by its name, under the call's
  `Trigger:`: `[paid] On /outbound/payment/accepted.`
- A callee with its own specification, e.g. a part released apart, is
  cited by the path of its call in `api.md`, in place of a channel
  and a format. Each answer of that call has its item, tagged with
  the answer's tag, and `request` and `failed` are reserved: the tags
  are exactly `request`, the answers' tags and `failed`.
- A callee without one, e.g. a third-party API, is described by its
  channel, its format and its answers.

An anonymous section, a send, a fetch, and a send to a part with
its own specification:

```
Statements:
- [!delivery] Sends are delivered at least once, through an outbox
  stored with the change.

## Welcome email

After:
- /accounts/operations/sign-up/created

Request:
- [message] Email to `<account>`'s email, text /contents/welcome,
  showing `<account>`'s name.

Answers:
- [sent] An answer 2xx from the mail service.
- [failed] Any other answer, or none within 10 s: retried 3 times,
  1 min apart, then dropped.

## Exchange rate

For:
- `currency`: a /shop/model/currency.

Request:
- [request] GET `https://rates.example.com/latest?base=EUR`, JSON.

Answers:
- [rate] An answer 200 with a rate for `currency`: yields it, cached
  1 h.
- [none] An answer 200 without it: yields no rate.
- [failed] Any other answer, or none within 2 s: fails.

## Invoice

After:
- /orders/operations/checkout/placed

Request:
- [request] /billing/api/create-invoice, with `<order>`'s total.

Answers:
- [created] Sent.
- [over-limit] Dropped.
- [failed] Any other answer, or none within 5 s: retried 3 times,
  then dropped.
```

Where the outbound calls live:

- The project chooses: one `outbound.md` per domain when its domains
  have calls of their own, or one top-level `outbound.md`.
- `_outbound/README.md`, the map of a large interface, lists the
  calls under `Sections:`.

### technical.md

How the software is built and tested: what is checked in review, not
by a test, and the tests themselves.

```
# <domain>: technical

Stack:
- <Language, framework, storage, main dependency.>
- <Where it runs, and its configuration.>

Architecture:
- <A part, and how it talks to the others.>
- The operations run on <part>.
- <Operation path> runs on <part>.
- <The repository layout.>

Conventions:
- <A code rule the human cares about.>
- [!<tag>] <A rule another document cites, e.g. a mitigation of
  `security.md`.>

Test levels:
- <Level>: <tool>; it observes <what>, and cannot observe <what>.

Test budget:
- <Suite>: at most <duration> on <machine>.

Test rules:
- <A test rule the human cares about.>

Checks:
- Full: `<command>`, running <tests, lint, types, audit>.
- Impacted: `<command>`, running the tests it is given.
- Release: `<command>`, running <what>.
```

Sections:

- `technical.md` has only its anonymous section: `Stack:`,
  `Architecture:`, `Conventions:`, `Test levels:`, `Test budget:`,
  `Test rules:`, then `Checks:`.
- `Stack:`, `Test levels:`, `Test budget:` and `Checks:` always;
  `Architecture:` when the software has more than one part, e.g. a
  server and a single-page application; the others when the human
  cares about one.


- With one part, the item of the operations goes in `Stack:`, and
  the repository layout in `Conventions:`.
- Its statements carry no tag, except a rule another document cites,
  tagged `!`: `[!hashed]`, its path `/technical/general/hashed`.

Where it lives:

- The top level has one `technical.md`, for the whole software.
- A domain may have its own, holding only what holds for that domain
  alone: where its operations run, a convention of its own. Each of
  its clauses is optional.
- It adds to the top-level one and never contradicts it: a statement
  of the top level holds in every domain.

What it holds:

- What is checked in review, not by a test: the stack, the parts,
  the conventions; and the tests.
- A statement a test can observe through an interface goes in that
  interface's document: a refused request in `api.md`, a redirect in
  `ui.md`, what a send answers in `outbound.md`; and a response time
  in `performance.md`, a logo in the design. `technical.md` keeps
  the tool behind it, e.g. the mail server.
- By the silver rule, a choice the human does not care about is left
  to the agent.

Where the operations run:

- One item of `Architecture:`, or of `Stack:` with one part, says
  where operations run: `The operations run on the
  server.` At the top level, it holds for every operation; in a
  domain, for the operations of that domain.
- An item naming an operation says where that operation runs:
  `/accounts/operations/choose-language runs on the frontend.` It holds
  for that operation, in place of the item of its level. It is in the
  top-level `technical.md` or in that of the operation's domain.
- The top-level `technical.md` has the item of the operations when
  it holds for every operation not named. Otherwise, each domain has
  it in its own `technical.md`, and the top level has none.
- Each operation is under exactly one such item.
- A run of `ui.md` crosses a network when its operation runs on
  another part than the page, reached over a network: it has a
  `no-answer` outcome. A command line running its operations in its
  own process has none.

Tests:

- `Test levels:`: one item per level, its tool, what it observes and
  what it cannot. With a `performance.md`, a level observes the
  response times, on data seeded to its sizes.
- `Test budget:`: one item per suite, from its first test: the longest
  its run may take, on a given machine. Each run reports its
  duration and its slowest tests.
- `Test rules:`: the test rules the human cares about, e.g. a real
  database, waiting on a condition, moving time only through the
  clock.
- `Checks:`:
  - `Full`, always: every test, the lint, the types, and the
    dependency audit when the software is exposed. It closes a phase.
  - `Impacted`, optional: it runs the tests the plugin selects from
    the specification, those citing a path the change adds or
    changes, and those the project's own tool selects from the
    changed code, e.g. pytest-testmon. Without it, the selected tests
    run with the test runner.
  - `Release`, optional: what runs only before a release, e.g. other
    browsers.

Coverage:

- The project chooses which level covers what. A statement is covered
  by a test at a level that can observe it, as `Test levels:` says.
- Each scenario is covered by one end-to-end test, citing its path,
  e.g. `/scenarios/first-board`.
- A cited case is covered on each operation that lists it, under that
  operation's path, e.g. `/boards/operations/rename/owner`.
- An event of `ui.md` is covered as each variant of the elements it
  changes.
- A definition is covered through the statements that use it.
- A statement no level can observe is tagged `!` and checked in
  review.

A web application in two parts:

```
# Board: technical

Stack:
- Backend: Python 3.14, FastAPI, SQLite through SQLAlchemy 2; schema
  changes are Alembic migrations, applied at start.
- Frontend: React, TypeScript in strict mode, built by Vite.
- One Docker image, behind the host's reverse proxy; configuration
  by environment variables only.

Architecture:
- The frontend is a single-page application; it calls the backend's
  JSON API under `/api/`, and the backend serves its build for every
  other path.
- The operations run on the backend.
- /accounts/operations/choose-language runs on the frontend.
- `backend/`, `frontend/`, `e2e/` for the browser tests.

Conventions:
- The code reads the current time only from one clock, given to the
  application when it is built.
- [!hashed] Passwords are stored only as Argon2id hashes.

Test levels:
- API: pytest and FastAPI's test client; it observes the results and
  the state, and cannot observe the browser.
- Browser: Playwright on Chromium, through the built image; it
  observes the display and the triggers.

Test budget:
- API: at most 1 min on 8 cores.
- Browser: at most 3 min on 8 cores.

Test rules:
- Tests wait on a condition, never for a fixed time.
- A test moves time only through the application's clock.

Checks:
- Full: `./check`, running the tests, Ruff, mypy, tsc, ESLint,
  pip-audit and npm audit.
- Impacted: `./check --tests`, running the tests it is given, with
  pytest-testmon.
```

### security.md

The threat model: what the software protects, from whom, and where
trust changes; then each threat, mitigated by statements of behavior
or accepted by the human.

```
# <domain>: security

Assets:
- <What the software protects.>

Actors:
- <Whom it defends against.>

Trust:
- <Who> trust <whom>.

## <Boundary>

Exposes:
- <What it exposes>, for <whom>.

Threats:
- [<tag>] <A threat on an asset.>
  - Mitigated: <how, in a few words>.
    - <path of a statement or a section that mitigates it>
  - Accepted: <what the attacker still gets, and its bound>.
```

Sections:

- The anonymous section holds `Assets:`, `Actors:` and `Trust:`, in
  this order, untagged.
- `Trust:` holds the pairs of actors that trust each other: `The
  managers of an association trust each other.` A pair it covers
  needs no threat.
- Then one section per boundary, named after it: `Exposes:`, what it
  exposes and the actors at it, then `Threats:`, when it has some.
- A threat across several boundaries is split into one per boundary,
  each with its own tag. Its path is `/security/<boundary>/<tag>`.

Where it lives:

- The top level always has one `security.md`. With nothing to
  defend, its `Assets:` has one item, `None: <why>.` Empty, it is not written yet.
- A domain may have its own, for the threats on its own assets. Each
  of its clauses and sections is optional.
- It adds to the top-level one and never contradicts it.
- A threat sits under a boundary of its own `security.md`, or of the
  `security.md` of a domain it depends on, in a section of the same
  name holding only `Threats:`; a threat of the top level, under any.
  Boundaries and actors several domains share go in a domain they
  depend on.
- A domain's threat cites the statements of its domain and of the
  domains it depends on.

Threats:

- A threat is one tagged item on an asset, then its ruling in nested
  items:
  - `Mitigated: <how, in a few words>.`, then one nested item per
    path of a statement that mitigates it, or of a section, which
    stands for every statement under it;
  - `Accepted: <what the attacker still gets, and its bound>.`
  - A partial ruling has both.
- The words after `Mitigated:` say what its paths state, without
  restating them; the statements hold the detail.
- The text of a ruling may refer to another threat's ruling, by its
  path: `as /security/own-browser/stolen-session says`. Its
  nested paths are statements of behavior, never a threat.
- A mitigation is stated where its behavior lives, e.g. a case of
  `operations.md`, an answer of `api.md`, a `!` rule of
  `technical.md`, and tested like any other statement. One that
  depends on something running, e.g. a cron job, cites `api.md`.

What it holds:

- By the silver rule, only the threats where another choice would
  matter to the human.
- Each actor at a boundary, and each asset that an operation
  reachable across it reads or changes for that actor: a threat of
  that boundary covers the pair, unless `Trust:` does.

Coverage:

- A threat is covered by the test of an abuse scenario that plays
  it: its `Plays:` cites the threat's path, e.g.
  `/security/public/guess`.
- A threat no scenario plays is tagged `!`: `[!enumeration]`. Its
  mitigation is covered by the tests of the statements it cites.

A web application where associations share a schedule; an abuse
scenario plays `[guess]`:

```
# Schedule: security

Assets:
- The schedule of each association: who may read it, and who may
  change it.
- The users' emails.

Actors:
- An anonymous attacker on the internet.
- A member of another association.
- A volunteer acting beyond their role.
- Someone with access to a user's inbox.

Trust:
- The managers of an association trust each other.

## Public

Exposes:
- The public pages and actions, for anyone.

Threats:
- [guess] An attacker guesses a token or a session id.
  - Mitigated: tokens and session ids too long to guess.
    - /technical/general/token
- [!enumeration] Someone who knows an email learns whether it has an
  account.
  - Accepted: Sign in tells whether it has an account.
- [!code-guess] An attacker tries sign-in codes against an email.
  - Mitigated: a code lasts 5 wrong tries, and an email gets at most
    5 codes an hour.
    - /accounts/operations/sign-in-by-code/invalid
    - /accounts/operations/request-sign-in-code/too-many
  - Accepted: 5 codes an hour, 5 tries each, for each email, against
    a million codes.

## Association

Exposes:
- The pages and actions of an association, for its members, as
  volunteer or manager.

Threats:
- [!other-association] A user who is not a member reads or changes an
  association.
  - Mitigated: every operation of an association refuses
    non-members.
    - /accounts/operations/member-request/not-member
- [!volunteer] A volunteer runs an operation of the managers.
  - Mitigated: the managers' operations refuse volunteers.
    - /accounts/operations/manager-request/volunteer
- [!former-member] A removed member keeps reaching the association
  with their session.
  - Mitigated: removal ends the membership, which the mitigation of
    /security/association/other-association then refuses.
    - /accounts/operations/remove-member

## Inbox

Exposes:
- The email inbox, which receives the sign-in codes, for whoever can
  read it.

Threats:
- [!inbox-code] Someone with access to the inbox signs in with a code
  from it.
  - Mitigated: a code lasts 30 minutes and one sign-in.
    - /accounts/operations/request-sign-in-code/sent
    - /accounts/operations/sign-in-by-code/signed-in
  - Accepted: the user's account, by asking for a code while reading
    the inbox.
```

### performance.md

How large the data grows, and how fast the software answers at that
size. The human states both: the agent cannot guess them. Tests then
check the times against data of that size, so a slow read, e.g. one
without an index, fails a test.

```
# <software>: performance

Sizes:
- <Path of a section of model.md>: <how many, at a horizon>.
- <An input that can be large>: <how large>.

Measured:
- <Where, from what to what>, on <machine>, at the sizes above.

Response times:
- [<tag>] <Pages, runs or calls>: at most <duration>.
```

Sections:

- `performance.md` has only its anonymous section: `Sizes:`,
  `Measured:`, then `Response times:`.
- `Sizes:`: one item per section of `model.md` whose values the
  state holds with no maximum number, e.g. an entity: its path, then
  how many, in all or per owner, at a horizon, e.g. `after 5 years`.
  Then one item per input that can be large, e.g. an uploaded file.
  Its items carry no tag.
- `Measured:`: its one item says how a time is measured and on which
  machine, untagged.
- `Response times:`: one tagged item per limit: what it holds for,
  by path or as a group, then the duration: the pages and the runs
  of `ui.md`, the calls of `api.md`. Its path is
  `/performance/general/<tag>`.
- An item for a group names what it leaves out, e.g. `Every other
  page, run and call`: each is under exactly one limit.

Where it lives:

- Optional. When present, one `performance.md`, at the top level
  only.
- A part with its own specification has its own.

What it holds:

- By the silver rule, only the sizes and the limits the human cares
  about.
- Sizes and times, never how they are met, e.g. an index: that is
  left to the agent, and the tests check it.
- One request at a time: the load of concurrent requests is not
  covered.

Coverage:

- `technical.md` has a level that observes the response times, on
  data seeded to the sizes, e.g. `Performance: pytest against
  PostgreSQL seeded to the sizes of performance.md`.
- A limit is covered on each page, run and call it holds for: one
  test each, citing its path, e.g.
  `/performance/general/pages`.
- The sizes are not cited: the seed follows them. The level checks,
  before timing, that the seeded data reaches each size.

A web application where associations plan the shifts of their
members:

```
# Shifts: performance

Sizes:
- /core/model/association: 500, after 5 years.
- /core/model/membership: 50 per association.
- /planning/model/slot: 20 per association.
- /planning/model/registration: 2 per member per week, kept 5 years.
- /planning/model/absence: 10 per member per year, kept 5 years.

Measured:
- On the server, from the request received to the end of its
  answer, on 4 cores, at the sizes above.

Response times:
- [export] /api/export-registrations: at most 5 s.
- [pages] Every other page, run and call: at most 300 ms.
```

### contents.md

The communication goal of each text the software shows or sends: a
page, a help, an email, a notice. Whoever writes the text, the agent
or the human, writes it to its goal, and the review checks it against
its goal.

```
# <domain>: contents

Constraints:
- <A constraint every text meets, e.g. a tone, the one contact
  address.>

## <Text>

Goal:
- <What its reader learns or does.>

Constraints:
- <A constraint on its text, e.g. a part it gives, an order, a
  length.>
```

Sections:

- The anonymous section, when needed, holds `Constraints:`: those
  every text meets.
- Then one section per text, named after it.
- A section starts with `Goal:`, the communication goal of the text:
  what its reader learns or does, one goal per reader.
- `Constraints:` follows, when needed.
- No tags.

What it holds:

- Goals and constraints, in plain words. The wording is free within
  them.
- The text itself is written elsewhere: by the agent, in the code;
  or by the human, in sources `technical.md` names, e.g. the pages of
  a static site.
- A text that appears exactly, e.g. a label or the subject of an
  email, is a tagged statement of `ui.md` or `outbound.md`, and
  tested.
- A goal is a purpose, not a reason.
- By the silver rule, only the texts whose goal the human cares
  about: a message `ui.md` gives in full needs no section.

Citations:

- The part of an interface a text belongs to cites its section, by
  path: a page, a dialog or a component by its clause `Text:`; an
  element or a send in its item, `text /contents/<text>`.
- A citation of a text adds no tag.
- Every section is cited.

Where it lives:

- In the domain of the interfaces that cite it, or at the top level
  when a top-level interface does.
- A large one may be a folder, `_contents/`, as
  a folder of one kind of Every document says:
  `/contents/welcome-email` for `_contents/welcome-email.md`.

Coverage:

- No test cites `contents.md`: the human reads the texts against
  their goals at the final review.
- The soundness check confirms that every text an interface shows or
  sends, beyond what it states exactly, cites a section.

A booking web application:

```
# Booking: contents

Constraints:
- Informal, with no technical terms.
- The only contact given is the support address.

## Welcome email

Goal:
- The new member knows their account is ready, and makes a first
  booking.

Constraints:
- It gives the link to the booking page.
- At most five short lines.

## Page Help

Goal:
- The member understands how a booking is confirmed and cancelled.
- The manager knows how to open a slot.
```

### design.md

The look: the mockups of `ui.md`, and the look rules they cannot
show. Both are checked by eye.

`design.md`, without mockups:

```
# <domain>: design

Statements:
- <A look rule the mockups cannot show, e.g. a font, a change with
  the screen width, an animation.>
```

`_design/`, with mockups:

```
_design/
  general.md        the look rules, titled # <domain>: general
  <section>.html    one mockup per section of ui.md with a look of its own
  ...               the files the mockups share, e.g. a style sheet, sample images
```

Mockups:

- One mockup per section of `ui.md` with a look of its own: a page,
  a dialog or a component. It is named after its section's slug:
  `_design/page-day.html` for Page Day.
- It is drawn from its section: it shows the elements of the
  section, and nothing the section lacks.
- One titled frame per variant: each state of the section, each
  screen width its look changes at. Every frame has real content.
- A component's mockup shows each of its variants; a page's mockup
  shows each component once, in place, in one variant.
- The format is the project's, e.g. static HTML pages sharing a
  style sheet.

Look rules:

- Only what the mockups cannot show: what changes between and beyond
  the frames, e.g. with the screen width, an animation; and what
  holds for every page, e.g. the fonts, a punctuation.
- A rule the mockups show is left to them.
- Under `Statements:` of the anonymous section, untagged.

Where it lives:

- `design.md` or `_design/`, never both: `design.md` holds the look
  rules alone; `_design/` takes its place once there is a mockup,
  its `general.md` holding the look rules.
- Next to the `ui.md` it is drawn from, usually at the top level.

Coverage:

- No test cites the design: the human checks the look by eye at
  review.
- The soundness check confirms that each mockup shows every element
  and variant of its section, and nothing more.

The look rules of a website designed for phones first:

```
# Photos: general

Statements:
- Designed first for a phone; on a wider screen, the text column
  grows up to 40 rem.
- The visitor's system font, with no downloaded font.
- A photo on its own page is shown whole; in a list, it is cropped
  to a 3:2 thumbnail.
- The slideshow fades from one photo to the next every 1.5 s; when
  the visitor asks for less motion, it changes without fading.
```

### scenarios.md

The journeys through the software, each from a starting state, step by
step. Each is one end-to-end test, and the human tries the software
by them.

```
# <domain>: scenarios

## <Scenario>

Plays:
- <path of a threat>

Start:
- <A fact of the starting state.>

Steps:
1. <An action through an interface, or what the actor then gets
   back.>
```

Sections:

- One section per scenario, named after it.
- `Plays:` comes first in an abuse scenario only: the paths of the
  threats it plays, one per item.
- Then `Start:`, the starting state, one fact per item.
- Then `Steps:`, a numbered list.
- No tags: neither the scenario nor its steps.

Steps:

- A step is an action through an interface, or what the actor then
  gets back:
  - an action: a trigger of `ui.md`, or a call of `api.md`, e.g. a
    command, a cron job, a webhook;
  - what comes back: a display, an answer, or a send of
    `outbound.md`, e.g. the email the user receives.
- The actor is whoever acts at the step: a person, or something
  outside the software.
- Each action is available at its step, and each thing got back is
  what the operations and the interfaces give.
- In plain words; an exact value only when it is the point of the
  step.

Abuse scenarios:

- An abuse scenario has an attacker of `security.md` as its actor,
  and its `Plays:` cites the threats it plays.
- Its steps are requests across a boundary of `security.md`, beyond
  what the UI offers when the attack needs it, e.g. a forged request.
- It ends on the refusal or the limit a mitigation states.

What it holds:

- By the silver rule, the journeys the human wants to try: the main
  paths of a user, and an abuse scenario for each threat the human
  wants played end to end. Each statement has its own test: no
  scenario per operation.
- A scenario adds no rule: what it shows follows from the model, the
  operations and the interfaces. A thing shown that no statement
  gives is a missing statement, added to its document.

Where it lives:

- At the top level, or in a domain when it uses only the interfaces of
  that domain and of the domains it depends on.
- A large one may be a folder, `_scenarios/`, as
  a folder of one kind of Every document says: one
  scenario per file, `/scenarios/checkout` for
  `_scenarios/checkout.md`.

Coverage:

- Each scenario is covered by one end-to-end test, citing its path,
  e.g. `/scenarios/first-booking`.
- A threat under `Plays:` of a scenario is covered by the test
  of that scenario.
- Each path under `Plays:` is a threat, tagged without `!`.

A web application where associations share a schedule, with the
threats of `security.md`:

```
# Schedule: scenarios

## First booking

Start:
- Ann is a member of the association Riverside.
- She is signed out.

Steps:
1. Ann asks for a sign-in code for her email.
2. She receives an email with the code.
3. She types the code: the schedule of Riverside opens.
4. She books a free slot.
5. The slot shows her name.

## Session guess

Plays:
- /security/public/guess

Start:
- Ann is signed in.

Steps:
1. An attacker calls the schedule of Riverside with random session
   ids.
2. Each call answers the sign-in page.
```

## Verification

Starts at your hand-over, once the checks below pass.

1. The human reviews the changes (`git diff`), staging each file or
   hunk once read, and rules on each mark or edits the artifacts
   directly. A patch of a feature reads as a change of `docs/`
   once opened: `/dev43:open <feature> <n>`, then `git diff -- docs`
   shows the feature up to it; `/dev43:save` closes it.
2. Apply the rulings, remove the marks, and run the checks again. The
   review is done when all changes are staged, new files included.

The human also judges the size of the increment. If they decide to
split it, return to Exploration and narrow the scope, recorded in the
next commit; the rest becomes a later increment.

Script checks: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py" spec`.

- [paths] Every path a document cites resolves, and none is defined
  twice; `docs/` cites nothing in `docs_future/`.
- [form] Every document follows the form: its title
  `# <domain>: <role>`, from its path, the top level under one name;
  in each section, only clauses of its document's words, in their
  order, each once and followed by a list, `Statements:` anywhere;
  no `###`, no table, no `##` named `General`; a document with only
  its anonymous section has no `##`; every operation has `Cases:`; a
  file of a folder of one kind is one section, with no `##`; a kind
  is a file or a folder, never both.
- [names] A type or operation has the same section name in every
  document.
- [overlap] Every patch of a feature applies to `docs/` with the
  patches before it. [paths], [form], [names], [depends], [model],
  [definitions], [operations], [interfaces], [documents],
  [technical], [security], [scenarios], [performance],
  [migrations] and [local-names] also run
  on `docs/` after each patch,
  and report what the patch brings.
- [depends] A domain cites only itself and the domains it declares,
  never the top level, which cites any domain; dependencies have no
  cycle; each `Extends` path is an operation of a declared domain;
  an operation cites no interface.
  The script also lists, for each changed operation, its dependent
  domains and its extensions: they are the input of [soundness].
- [operations] In `operations.md`, each operation has `Cases:`:
  one unnumbered case without a guard, or numbered cases, the last
  `Otherwise`; a guard on the case's line ends with `:` when items
  follow, `.` otherwise; a case without one starts with
  `- When all of:` or `- When any of:`. An extension names every
  inherited input and lists every inherited case in order, with its
  tag, but a free one its own cases replace; its own cases have new
  tags; `applies, and:` only in another domain than the operation it
  extends, and never on an `unspecified` case. An `unspecified` case
  has no `Effect:` or `Result:`, and only in partial mode: the last
  `Dev43-Specification` trailer is `partial`. A same-name extension is in another domain and adds no
  case, input or result.
- [model] In `model.md`, a tag is in an `Invariants:`,
  `Definitions:` or `Statements:` clause; an entity is held in a field of the state, the first
  section, named after its domain, or `State` at the top level; a path used as a type is a section
  of a `model.md`, and cites like any other.
- [definitions] A definition is a tag, then its signature, under the
  same name, unique among its domain and the domains it depends on. A
  call, alone in its backticks, names a definition of these, at the
  top level of any domain, and gives each argument. No name is in
  bold.
- [local-names] A local name, `<word>`, stands in backticks or inside
  the quotes of a displayed text.
- [interfaces] In `ui.md`, `api.md` and `outbound.md`, file or
  folder, an interface runs a same-name extension by the path of the
  operation it extends.
  - In `ui.md`: a section is `Page <name>`, `Dialog <name>` or
    `Component <name>`; a page has `Route:`; an event of `Events:`
    says `On <trigger>:` or `On any of:`, and `Does:` follows the
    items of `On any of:`; a trigger ends with an element, `close of`
    a dialog, or is an outcome, `arrival` or `every <duration>`; a
    cited `./<tag>` is an element, `./<event>/<outcome>` an outcome;
    each input of a run has a source: an element, a given value, a
    value of the route, a value its event raises, `Inputs:` of the
    anonymous section or `with`; an outcome runs no operation;
    outcomes follow `Outcomes:` under an event that runs an
    operation.
  - In `api.md`: a call has `Call:`, or `Trigger:`, its one item
    tagged, then `Runs:`.
  - In `outbound.md`: no line runs an operation; `After:` cites cases
    of operations; a call has `Request:`; a call to a callee with its
    own specification, its request starting with the path of a call
    of `api.md`, is tagged `request`, and its answers with exactly the
    tags of that call's answers and `failed`.
  - The answers of a run are tagged with exactly the cases of its
    operation, and in `ui.md` the reserved `no-answer` and
    `invalid-<input>`; a case the anonymous section answers has no
    line.
- [documents] The top level has `technical.md` and `security.md`.
- [technical] In each `technical.md`, a tag starts with `!`. The
  top-level one has `Stack:`, `Test levels:`, `Test budget:` and
  `Checks:`, which has a `Full:` item. Each operation is under
  exactly one item of `Stack:` or `Architecture:` saying where it
  runs: an item `<path> runs on …` naming it, in its domain's
  `technical.md` or the top level's; otherwise the item
  `The operations run …` of its domain or of the top level.
- [security] In each `security.md`, a threat is an item of
  `Threats:` in the section of a boundary; a section with `Exposes:`
  is a boundary, one without it names a boundary of a domain its
  domain depends on, any at the top level; a nested path of a ruling
  cites a statement or a section, never a threat.
- [scenarios] In `scenarios.md`, a scenario has `Steps:`, a numbered
  list; no tags; each path under `Plays:` is a threat, tagged without
  `!`.
- [performance] `performance.md` is at the top level only; only a
  limit of `Response times:` is tagged, and each is.
- [migrations] `migrations.md` is next to a `model.md`; each
  migration has `After:` when needed, then `Earlier:`, then `Cases:`
  in the form of `operations.md`, with no `Inputs:`, `Definitions:`,
  `Extends:` or `Result:`; `After:` cites only migrations, with no
  cycle.
- [outline] Every patch of a feature is an increment of its outline,
  not done; an increment without a patch names its shape,
  `code-only`, `tests-only` or `fix`, or reads `<Name> done`.
- [open] No feature is open.
- [not-testable] No statement keeps `(not testable)`: a `!` tag marks it.

As a notice, not a finding: [reach] lists the operations no `ui.md`
or `api.md` runs, no `Effect:` line runs and no operation extends.

Agent checks, by you, on the change:

- [placement] Every statement is in its document: data and
  invariants in the model, conditions and effects in the operations;
  the interfaces add only bindings, triggers, display and answers.
- [closed] The model declares every value the operations use; every
  operation declares its inputs.
- [meaning] Every type, field and variant states its meaning, unless
  its name makes it obvious.
- [duplicate] Nothing is stated twice or derivable from another line.
- [examples] Every example illustrates a statement ambiguous without
  it.
- [tags] Every statement of behavior has a tag.
- [silver] Every line closes the specification or passes the silver
  rule; delete the lines you are sure do neither.
- [why] No line gives a reason; reasons go to the commit body.

Agent check, in a fresh context (see `dev43:core`, Agent checks),
before the exit commit, gate or not, when the change touches the
model, the operations, the migrations, the UI, the design, the
contents, the scenarios, the threat model or the performance:

- [soundness] The `dev43:soundness` check: the operations keep the
  invariants, the threats are ruled, and the documents agree.

## Exit

No marks remain and the human approves, or the checks pass where
Verification has no gate. Next phase: the next one of the plan.
In the last phase, the human approves at the final review (see
`dev43:core`, Final review); Next is `Pause`.

Commit as `[<increment>] Specification` (see `dev43:core`, Git).
