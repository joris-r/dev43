# operations.md

With [model.md](model.md), the possible safe behavior: how the state
may change, and what may be returned from it. An operation takes
inputs, and its cases say what it may do: each case is a guard, an
effect on the state, a result. It is an action on the state of one instance
of one [part](technical.md#parts), at once.

An operation holds however it is called: the interfaces run it, give
its inputs, and hold no condition on the state. Nothing reaches the
state but through an operation, or a migration of stored data
([migrations.md](migrations.md)).

## Skeleton

```
Default part:
- <part>

Initial state:
- [<tag>] <State before the first operation.>

## <Operation>

<What it is for, only if unclear.>

Part:
- <part>

Refines:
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

- `Part:` is there only with several parts, in the anonymous section: every
  operation of the domain is on that part. When some are on another,
  `Default part:` takes its place, and each of these has its own `Part:`, as
  [On one instance](#on-one-instance) says.
- `Initial state:` is in the anonymous section, when the domain
  stores anything: that of each instance when it starts, for each state of the
  domain. Its tags have the
  segment `general`: `/operations/general/<tag>`.
- An operation's clauses are in this order: `Part:`, `Refines:`, `Inputs:`,
  `Definitions:`, `Cases:`; each but `Cases:` only when needed.

## On one instance

With several parts:

- An operation reads and writes the state of the instance that runs it, and
  nothing else: one that runs in a browser speaks of that browser, never of
  "every browser".
- Its `Part:` is that of the states it uses. It names no instance: how many
  there are is said by the part.
- An operation that uses no state is a computation. Its `Part:` has one item
  per part that runs it.
- What it needs from another instance is an input: a value, already old. If it
  matters that the value is still true, the guard compares it with the state.
- An identifier given as an input may name nothing: a case covers it.
- The initial state of an instance may use a value of another one, when a
  [channel](technical.md#channels) gives it at the start. It says whose value
  it is, and covers its absence:

  ```
  Initial state:
  - [page-language] A tab starts with `display-language(<language>)` as its
    `display.language`, `<language>` being the `kept.language` of its browser
    as the page loads.
  ```

  Here `display-language` gives a language for `none` too. A value that comes
  later, e.g. from a server, is asked by a call, at `start` in
  [ui.md](ui.md): the initial state is that of an instance still waiting.
- `now` is the clock of its instance. A time from another instance is an input
  like any other.
- Its result is a copy, true at the moment of the transition.
- A refinement, or an operation run by an effect, is on the same part and the
  same instance as the operation it is with.

Deleting a session on the server changes no browser: the token that one keeps
names nothing any more, and its next call says so.

## Cases

- A case is a guarded command: a guard, an effect, a result. The
  result varies from case to case.
- Cases are numbered, read in order: each guard includes "and none
  above holds".
- `Otherwise:` is a guard that always holds, for the last case only.
- Outside all its guards, an operation has nothing to say: there is no
  transition. What the caller is told is a matter of
  [the interfaces](interfaces.md).
- A case without effect nor result only gives a tag to a call, for an
  interface to answer or a test to cite. An interface needs it when what
  it answers depends on the state, e.g. `[taken]`. When it depends only
  on the inputs, the writer chooses: such a case, or `Invalid:` in the
  interface.
- An operation with one case writes it unnumbered, with a guard or
  without. Without one, an effect and a result together are its items.
- A guard of one condition is on the case's line:
  `When <condition>:` when items follow, `When <condition>.`
  otherwise.
  A guard of several is the case's first item, `- When all of:` or
  `- When any of:`, its conditions under it.
- A case has one tag: its conditions share it. Each condition that
  changes the effect or the result makes a case of its own, and each
  condition on the state that changes the interfaces' answer. Within a
  case, the effect and the result apply whole, whenever its guard holds.
- `Effect:` changes the state, one line each when several, as its
  items. A case without it changes nothing.
  It changes only the state of its domain; what it does not name
  stays as it was.
  When it deletes an entity, it also names the change of each field that
  designates it, within what the model says of that field: e.g. `owner`
  becomes `none`, or the tasks are deleted too. It says nothing of a field
  that keeps the identity, since that one does not change. In another
  domain, a refinement names the change.
  Another domain's state changes by an operation of that domain: the
  case runs it, from a domain depending on that one; a domain
  depending on the case's one refines the case's operation.
  So all that can change the state of a domain is in that domain, its
  refinements of other domains' operations included.
- `Result:` gives values back, each typed like an input, one line
  each when several. A case without it returns nothing. A deleted entity
  has no field left to read: the result gives the values themselves, read
  in the state before, e.g. the text of a removed task.
- An effect or a result may be any value such that a condition holds,
  e.g. `an id no card has`, or any `<slug>` such that
  `free-slug(<slug>, name, state.slugs)`: which one does not
  matter. Some value meets the condition whenever the case applies.
  Its test accepts every such value.
  A wider choice is said in general words, e.g. "some of the oldest
  sessions may be deleted". A [refinement](#refinement) may narrow a
  choice.
- In partial mode, a case left open says `unspecified` in place
  of its effect and its result, whole: no test cites it, and the code
  keeps its existing behavior there. A guard on the
  case's line ends with `: unspecified.`, e.g.
  ``2. [above-999] When `number` is above 999: unspecified.``, or
  `Otherwise: unspecified.`; after a compound guard, the last item
  is `- Unspecified.`
- `unspecified` is no decision: a choice left open keeps the
  invariants, `unspecified` keeps the existing behavior, unchecked
  against them. To change it, specify it first.
- The effect and the result read the state before; a new thing may
  take a local name, e.g. `<session>`. An entity given in a result is
  as the effect leaves it.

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

## Definitions

- The rules of every definition are in
  [the shared rules](README.md#definitions).
- A condition shared by several operations is a definition of
  `model.md`, which their guards call. Each operation states its own
  case, under the same tag.

`signed-in` is a definition of the model of `accounts`:

```
## Rename

Inputs:
- `session: optional /accounts/model/session`
- `now: /time/model/instant`
- `item: /boards/model/item`
- `title: /boards/model/title`

Cases:
1. [unauthenticated] When not `signed-in(session, now)`.
2. [unknown] When `item` names no item.
3. [owner] When `item.user` is not `session.user`.
4. [renamed] Otherwise:
   - Effect: the item has `title`.
   - Result: `item: /boards/model/item`, that item.
```

## Concurrency

- An operation is atomic: calls at the same time act as if one after
  the other, in some order. `technical.md` says how the code ensures
  it; review checks it, unless a test level covers it. Where that is hard, a
  [protocol](protocols.md) can study it.
- An operation called again, because the answer to its first run was lost,
  answers something true: e.g. a case `[held]`, when the caller already has
  the slot it asks for, in place of `[taken]`.
- The last write wins. When that is not acceptable, the operation
  takes the version seen as an input, and a case of its own covers
  an item changed since.

## Running an operation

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

## Refinement

A refinement, declared by `Refines:`, is the share of another domain
in the same operation: a shared event, as in Event-B composition, each
domain acting on its own state. It refines the operation, as
[Semantics](#semantics) says: it does what the operation allows, and
where the operation does nothing, it does nothing to that operation's
state.

- It has the name of the operation it refines, in a domain depending
  on that operation's.
- It is explicit: it names the same inputs, and lists every case, in
  order. A listed case cites the one stating it:
  `[<tag>] <path> applies.` It adds no case, no input and no result.
- `[<tag>] <path> applies, and:`, then an `Effect:` or a `Result:`,
  may:
  - add an effect, on the state of its own domain;
  - narrow a choice the case leaves open, in its effect or its
    result. It chooses among what the case allows, and some
    value remains; when several domains narrow the same choice, some
    value suits them all.
- It may use the local names of the case, e.g. `<user>`.
- It keeps the invariants of its domain that read the state of the
  other: they hold after the operation and all its refinements
  together. E.g. "the user of a booking exists" holds after
  `Delete account` because `bookings` also deletes the bookings.
- An `unspecified` case is listed with `applies.`: no refinement adds
  to it.
- It always runs with the operation it refines: an interface runs
  that operation, by its path.
- Every operation can be refined, and is a specification on its own:
  tests cite its cases.

```
## Delete account

Refines:
- /accounts/operations/delete-account

Inputs:
- `session: optional /accounts/model/session`
- `now: /time/model/instant`

Cases:
1. [unauthenticated] /accounts/operations/delete-account/unauthenticated applies.
2. [deleted] /accounts/operations/delete-account/deleted applies, and:
   - Effect: the bookings of `session.user` are
     deleted.
```

Users and associations share the addresses `/<slug>`. In `accounts`,
the slug of a new user is any one no user has:

```
## Sign up

Inputs:
- `email: /accounts/model/email`

Cases:
1. [taken] When a user has `email`.
2. [created] Otherwise:
   - Effect: a new user `<user>`, with `email` and any `<slug>` such
     that no user has it.
```

`associations` narrows that choice, and adds an effect:

```
## Sign up

Refines:
- /accounts/operations/sign-up

Inputs:
- `email: /accounts/model/email`

Cases:
1. [taken] /accounts/operations/sign-up/taken applies.
2. [created] /accounts/operations/sign-up/created applies, and:
   - Effect:
     - no association has `<slug>`;
     - a new association, whose one manager is `<user>`.
```

## Grammar

The notation is the one of [README.md](README.md#grammar), as is `tag`;
`type` and `definitions` are those of [model.md](model.md#grammar). In
`_operations/`, each section is a file, its title in place of the heading.

```
document    ::= [ part | default-part ] [ initial ] { section }
initial     ::= "Initial state:" { "- [" tag "] " <state> }
part        ::= "Part:"        "- " part-path { "- " part-path }
default-part
            ::= "Default part:"
                               "- " part-path
section     ::= operation | refinement
operation   ::= "## " <name> [ part ]
                [ inputs ] [ definitions ] cases
refinement  ::= "## " <name> [ part ]
                refines [ inputs ] [ definitions ]
                listed-cases

refines     ::= "Refines:"     "- " operation-path
inputs      ::= "Inputs:"      { "- `" <input> ": " type "`" }

cases       ::= "Cases:"       ( "- " only | numbered { numbered } )
numbered    ::= number ". " case
only        ::= case | "[" tag "] " effect-or-result
              | "[" tag "]" body
case        ::= "[" tag "] " guard "."
              | "[" tag "] " guard ":" body
              | "[" tag "] " guard ": unspecified."
              | "[" tag "]" compound [ body ]
guard       ::= "When " <condition> | "Otherwise"
compound    ::= "- When " conditions
conditions  ::= ( "all of:" | "any of:" ) { "- " condition }
condition   ::= <condition> | conditions

body        ::= "- " effect | "- " result
              | "- " effect "- " result
              | "- Unspecified."
effect-or-result
            ::= effect | result
effect      ::= "Effect: " change | "Effect:" { "- " change }
change      ::= <change of the state> | run
run         ::= "runs " operation-path
                [ " with " <value> { ", " <value> } ]
result      ::= "Result: " returned | "Result:" { "- " returned }
returned    ::= "`" <name> ": " type "`, " <value>

listed-cases
            ::= "Cases:"       ( "- " listed | numbered-listed
                                 { numbered-listed } )
numbered-listed
            ::= number ". " listed
listed      ::= "[" tag "] " case-path " applies."
              | "[" tag "] " case-path " applies, and:" body

operation-path
            ::= [ "/" <domain> ] "/operations/" <section>
case-path   ::= operation-path "/" tag
```

- With several parts, the anonymous section has `part`, and no operation
  does, or `default-part`; `part-path` is the one of [technical.md](technical.md#grammar).
  It has several items only for operations that use no state.
- `Otherwise` is only in the last of several cases.
- The items of a list end with `;`, the last one with `.`.
- `- Unspecified.` ends only a case with a compound guard. A listed
  case has none.

## Semantics

### Transitions

An operation is a set of transitions between valid
[states](model.md#state) of one instance, the safe ones. A transition has:

- a label: the operation, the case, and a value of its type for each
  input;
- the state before and the state after;
- the result, a value for each name the case returns.

The cases give the transitions, by predicates written in prose:

- a guard, on the state before and the inputs;
- an effect, on these and the state after;
- a result, on all of these and the values returned.

From a valid state, with given inputs, the first case whose guard holds
applies. Its transitions are all those that meet its effect and its
result. When several do, whatever the words that leave the choice, each is
allowed, and the specification does not say which one happens.

A predicate is precise even when it leaves a choice: for any state after
and any result, a reader can tell whether it allows them.

A case without effect is a transition like another, whose state after is
the state before.

When no guard holds, there is no transition: the operation has nothing to
say. An input not of its type has none either. In both, what the caller
is told belongs to [the interfaces](interfaces.md).

As a guarded command of the refinement calculus, with the guards G1 to Gn
and the bodies S1 to Sn, an operation is the choice between:

```
G1                                   → S1
not G1 and G2                        → S2
...
not (G1 or ... or Gn-1) and Gn       → Sn
```

These two change the state in the same way. The second has one more
label, `by-zero`, which an interface answers and a test cites:

```
Cases:
- [divided] When `b` is not 0:
  - Result: `quotient: integer`, `a` / `b`, rounded down.
```

```
Cases:
1. [by-zero] When `b` is 0.
2. [divided] Otherwise:
   - Result: `quotient: integer`, `a` / `b`, rounded down.
```

The transitions of an `unspecified` case are those of the existing code.

### Effects

- An effect says which values the data it names may have in the state
  after. All other data of its domain has the same value as in the state
  before. E.g. "the item has `title`" changes neither its owner nor the
  other items.
- The items of an effect hold together, as one conjunction: each reads the
  state before, and no two change the same data.
- A local name, e.g. `<session>`, stands for one value, the same in the
  effect and the result.
- A new entity has an identity that no entity had before. A deleted one
  is no longer in the state; a field that designated it changes only if
  the effect says so.
- `runs <operation>` stands for the effect of the case that the given
  inputs select, in the state before. The guard of the running case
  ensures that one applies.

### Refinements

- An operation and its refinements are one transition. Its label is the
  one of the operation; each domain says what its own data may be in
  the state after.
- `applies, and:` is a conjunction: the refinement meets the effect and
  the result of the case, and what it adds. So it can narrow a choice,
  never widen it.
- What is true after every possible transition of an operation is true
  after every transition of its refinement, the state the refinement
  adds left aside.

### Obligations

The guards, the effects and the results are free choices, provided that:

- **Initial state:** it is valid, whatever the values given at the start.
- **Invariants:** from a valid state, every transition of an operation,
  with all its refinements, leads to a valid state.
- **Well-definedness:** each part of a guard, an effect or a result has a
  value where it is read, as for a
  [definition](README.md#obligations-of-a-definition).
  What gives it one may be:
  - for all of them, the types of the inputs and the invariants, as the
    state before is valid, e.g. a guard reads the `due_at` of a tool with a
    borrower, when an invariant says that it has one;
  - for a guard, that no case above applies, e.g. a guard reads
    `item.user` after a case "When `item` names no item"; within `all of:`,
    that the conditions above it hold; within `any of:`, that they do not;
  - for an effect or a result, the guard of its case, and that no case
    above applies.
- **Feasibility:** when a case applies, some state after and some result
  meet its effect and its result, those of every refinement included.
- **Runs:** an operation run by another keeps the invariants alone, and one
  of its cases applies.

`dev43:soundness` checks them, after the proof obligations of the B method. It
reasons rather than proves: a counterexample, or an obligation it cannot decide,
goes to the human as a mark.
