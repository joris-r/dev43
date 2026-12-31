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

## Syntax

### Skeleton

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

An operation with one case writes it unnumbered, with a guard or without:

```
Cases:
- [<tag>] Effect: <change of the state>.
```

- `Part:` is there only with several parts, in the anonymous section: every
  operation of the domain is on that part. When some are on another,
  `Default part:` takes its place, and each of these has its own `Part:`.
- `Initial state:` is in the anonymous section, when the domain
  stores anything. Its tags have the segment `general`:
  `/operations/general/<tag>`.

### Cases

- A guard of one condition is on the case's line:
  `When <condition>:` when items follow, `When <condition>.`
  otherwise.
  A guard of several is the case's first item, `- When all of:` or
  `- When any of:`, its conditions under it.
- `Effect:` and `Result:` take one line each when several, as their items. A
  result is typed like an input.
- In partial mode, a case left open says `unspecified` in place
  of its effect and its result, whole. A guard on the
  case's line ends with `: unspecified.`, e.g.
  ``2. [above-999] When `number` is above 999: unspecified.``, or
  `Otherwise: unspecified.`; after a compound guard, the last item
  is `- Unspecified.`
- An effect may run another operation:
  `Effect: runs /core/operations/give-name with member, name.`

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

### Refinements

A refinement is declared by `Refines:`. It lists every case of the operation
it refines, in order, each with the path of the one that states it:

- `[<tag>] <path> applies.` takes the case as it is;
- `[<tag>] <path> applies, and:`, then an `Effect:` or a `Result:`, adds to
  it.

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

### Grammar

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

- `part-path` is the one of [technical.md](technical.md#grammar). There are
  several only for operations that use no state.
- The items of a list end with `;`, the last one with `.`.
- `- Unspecified.` ends only a case with a compound guard. A listed
  case has none.

## Well-formedness

The conditions on every document are in
[README.md](README.md#well-formedness); here are those of the operations.

`/specification/depends` also requires:

- Each path under `Refines:` is an operation of a declared domain.
- An operation cites no interface.

`/specification/unchecked` also lists:

- `Initial state:` is there when the domain stores anything.

### [operations]

The cases:

- An operation has one unnumbered case, or numbered cases.
- `Otherwise` is only the last of several cases.
- A numbered case starts with its guard: on its line, or as its first
  item, `- When all of:` or `- When any of:`.
- A guard on the line of its case ends with `:` when items follow, `.`
  otherwise. No effect or result is on that line.
- An `unspecified` case has no `Effect:` or `Result:`. There is one only while
  the specification is partial.

The parts, when there are several:

- The anonymous section has `Part:` or `Default part:`, the latter with one
  part. An operation has its own `Part:` only with `Default part:`, and
  another part than it.
- An operation names only states of its part, as far as a script can tell.
  With several items under `Part:`, it names none.
- A refinement, or an operation run by an effect, is on the part of the
  operation it is with.

A refinement:

- has the name of the operation it refines;
- names its inputs, and no other;
- lists its cases, all, in order, with their tags, and no other;
- adds no result;
- has items after `applies, and:`, which is never on an `unspecified` case.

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
applies: each guard includes "and none above holds", and `Otherwise` always
holds. Its transitions are all those that meet its effect and its
result. When several do, whatever the words that leave the choice, each is
allowed, and the specification does not say which one happens.

A predicate is precise even when it leaves a choice: for any state after
and any result, a reader can tell whether it allows them.

A case without effect is a transition like another, whose state after is
the state before. One without result returns nothing.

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

The transitions of an `unspecified` case are those of the existing code. It is
no decision: a choice left open keeps the invariants, `unspecified` keeps the
existing behavior, unchecked against them. To change it, it is specified
first.

### Effects

- An effect says which values the data it names may have in the state
  after. All other data of its domain has the same value as in the state
  before. E.g. "the item has `title`" changes neither its owner nor the
  other items.
- The items of an effect hold together, as one conjunction: each reads the
  state before.
- A local name, e.g. `<session>`, stands for one value, the same in the
  effect and the result.
- A new entity has an identity that no entity had before. A deleted one
  is no longer in the state; a field that designated it changes only if
  the effect says so, e.g. `owner` becomes `none`, or the tasks are deleted
  too. A field that keeps the identity does not change, so the effect says
  nothing of it.
- It changes only the state of its domain. That of another domain changes by
  an operation of that domain: the case [runs](#running-an-operation) it, when
  its domain depends on that one; in the other direction, that domain
  [refines](#refinement) the operation. So all that can change the state of a
  domain is in that domain, its refinements of other domains' operations
  included.

### Results

- A result reads the inputs, the state before and the things the effect makes.
  An entity given in a result is as the effect leaves it.
- A deleted entity has no field left to read: the result gives the values
  themselves, read in the state before, e.g. the text of a removed task.

### Choices

- An effect or a result may be any value such that a condition holds,
  e.g. `an id no card has`, or any `<slug>` such that
  `free-slug(<slug>, name, state.slugs)`: which one does not
  matter.
- A wider choice is said in general words, e.g. "some of the oldest
  sessions may be deleted".
- A [refinement](#refinement) may narrow a choice.

### On one instance

With several parts:

- An operation reads and writes the state of the instance that runs it, and
  nothing else: one that runs in a browser speaks of that browser, never of
  "every browser".
- Its `Part:` is that of the states it uses. It names no instance: how many
  there are is said by the part.
- An operation that uses no state is a computation. Its `Part:` has one item
  per part that runs it.
- What it needs from another instance is an input: a value, already old.
- The initial state is that of each instance when it starts, for each state of
  the domain. It may use a value of another instance, when a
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
- A refinement, or an operation run by an effect, is on the same instance as
  the operation it is with.

Deleting a session on the server changes no browser: the token that one keeps
names nothing any more, and its next call says so.

### Concurrency

- An operation is atomic: calls at the same time act as if one after
  the other, in some order. `technical.md` says how the code ensures it.
  Where that is hard, a [protocol](protocols.md) can study it.
- The last write wins, unless a case says otherwise.
- An operation called again, because the answer to its first run was lost,
  answers something true: e.g. a case `[held]`, when the caller already has
  the slot it asks for, in place of `[taken]`.

### Running an operation

An effect shared by several operations is an operation of its own, which an
`Effect:` line runs.

- `runs <operation>` stands for the effect of the case that the given
  inputs select, in the state before.
- It runs in parallel with the other effects of the case.
- Its inputs may name a new thing of the case, e.g. `<account>`: the
  run reads the state before, where that thing is not yet.
- Its result is not used.

```
- Effect:
  - a new account `<account>` with `email`;
  - runs /accounts/operations/start-session with `<account>`, `now`.
```

### Refinement

A refinement is the share of another domain in the same operation, in a domain
depending on the operation's: a shared event, as in Event-B composition, each
domain acting on its own state.

- An operation and its refinements are one transition. Its label is the
  one of the operation; each domain says what its own data may be in
  the state after.
- `applies, and:` is a conjunction: the refinement meets the effect and
  the result of the case, and what it adds. So it can narrow a choice,
  never widen it. It may:
  - add an effect, on the state of its own domain;
  - narrow a choice the case leaves open, in its effect or its result.
- What is true after every possible transition of an operation is true
  after every transition of its refinement, the state the refinement
  adds left aside.
- It may use the local names of the case, e.g. `<user>`.
- It always runs with the operation it refines: an interface runs
  that operation, by its path.
- Every operation can be refined, and is a specification on its own:
  tests cite its cases.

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

### Obligations

The guards, the effects and the results are free choices, provided that:

- [initial] The initial state is valid, whatever the values given at the
  start.
- [invariants] From a valid state, every transition of an operation leads to a
  state that meets the invariants of its domain.
- [dependents] With all its refinements, it also meets the invariants of every
  domain that depends on its domain. E.g. "the user of a booking exists" holds
  after `Delete account` because `bookings` also deletes the bookings.
- `/specification/model/references` holds after each case that deletes an
  entity: the case, or a refinement, names the change of each field that
  designates it, within what the model says of that field.
- [determined] A case fixes the state after it and its result, but for the
  choices it leaves open.
- Each part of a guard, an effect or a result meets
  `/specification/well-defined`. What gives it a value may be:
  - for all of them, the types of the inputs and the invariants, as the
    state before is valid, e.g. a guard reads the `due_at` of a tool with a
    borrower, when an invariant says that it has one;
  - for a guard, that no case above applies, e.g. a guard reads
    `item.user` after a case "When `item` names no item"; within `all of:`,
    that the conditions above it hold; within `any of:`, that they do not;
  - for an effect or a result, the guard of its case, and that no case
    above applies.
- [feasible] When a case applies, some state after and some result
  meet its effect and its result, those of every refinement included. When
  several domains narrow the same choice, some value suits them all.
- [parallel] No two items of an effect change the same data, the operations
  they run included. An operation run by another keeps the invariants alone,
  and one of its cases applies whenever the running case does.
- [refinement] What a refinement adds only changes the state of its own
  domain, or chooses among what the case allows.
- [one-part] With several parts, neither a case nor the initial state changes
  another instance, or reads one but as an input or by a channel at the start.
  When it matters that such an input is still true, the guard compares it with
  the state; an identifier that may name nothing has its case.
- [state] Every value read or changed is declared in the model, every value
  changed is of the domain, and every field gets its value from the initial
  state or an operation.

An agent checks them, after the proof obligations of the B method. It
reasons rather than proves: it asks the human on a counterexample, or on an
obligation it cannot decide.

### What a test establishes

- The initial state: what the software gives before any operation.
- A case: from a state meeting its guard, its result and the state after it,
  what must not change included, e.g. the other elements of a collection.
- A case without effect: the state unchanged, and its result if any.
- A choice left open: any value it allows is accepted.
- A case listed by a refinement, cited by its own path: what the refinement
  adds or narrows. It also covers the case it cites.
- An `unspecified` case has no test.

## Advice

- Each condition that changes the effect or the result makes a case of its
  own, and each condition on the state that changes the interfaces' answer.
- A case without effect nor result only gives a tag to a call, for an
  interface to answer or a test to cite. An interface needs it when what
  it answers depends on the state, e.g. `[taken]`. When it depends only
  on the inputs, the writer chooses: such a case, or `Invalid:` in the
  interface. These two change the state in the same way; the second has one
  more label, `by-zero`:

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
- When the last write must not win, the operation takes the version seen as an
  input, and a case of its own covers an item changed since.
- A condition shared by several operations is a definition of
  `model.md`, which their guards call. Each operation states its own
  case, under the same tag. Here `signed-in` is a definition of the model of
  `accounts`:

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
