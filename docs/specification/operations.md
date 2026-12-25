# operations.md

With [model.md](model.md), the possible safe behavior: how the state
may change, and what may be returned from it. An operation takes
inputs, and its cases say what it may do: each case is a guard, an
effect on the state, a result.

An operation holds however it is called: the interfaces run it, give
its inputs, and hold no condition on the model. Nothing reaches the
state but through an operation, or a migration of stored data
([migrations.md](migrations.md)).

## Skeleton

```
Initial state:
- [<tag>] <State before the first operation.>

## <Operation>

Purpose:
- <Purpose, only if unclear.>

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

- `Initial state:` is in the anonymous section, when the domain
  stores anything; `Statements:` may follow it. Its tags have the
  segment `general`: `/operations/general/<tag>`.
- An operation's clauses are in this order: `Purpose:`, `Refines:`,
  `Inputs:`, `Definitions:`, `Cases:`; each but `Cases:` only when
  needed.

## Cases

- A case is a guarded command: a guard, an effect, a result. The
  result varies from case to case.
- Cases are numbered, read in order: each guard includes "and none
  above holds".
- `Otherwise:` is a guard that always holds, for the last case only.
- Outside all its guards, an operation changes nothing and returns
  nothing. What the caller is told is a matter of the interfaces.
- An operation with one case writes it unnumbered, with a guard or
  without.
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
  stays as it was. When it deletes an entity, it says what becomes of
  what refers to it, unless the model does.
  Another domain's state changes by an operation of that domain: the
  case runs it, from a domain depending on that one; a domain
  depending on the case's one refines the case's operation.
  So all that can change the state of a domain is in that domain, its
  refinements of other domains' operations included.
- `Result:` gives values back, each typed like an input, one line
  each when several. A case without it returns nothing.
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

## Semantics

An operation is a guarded command of the refinement calculus. With the
guards G1 to Gn and the bodies S1 to Sn, it is the choice between:

```
G1                      → S1
not G1 and G2           → S2
...
not (G1 or ... or Gn)   → skip
```

`skip` changes nothing and returns nothing. These two are the same
operation; the second one gives a tag to the call outside the guard:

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

The guards, the effects and the results are free choices, under two
obligations:

- Invariants: when the invariants hold and the guard of a case holds,
  they hold after its effect, whichever value it chooses. `skip` keeps
  them.
- Refinement: what is true after every possible run of an operation is
  true after every run of its [refinement](#refinement), the state the
  refinement adds left aside.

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
- `visitor: /accounts/model/visitor`
- `now: /time/model/instant`
- `item: /boards/model/item`
- `title: /boards/model/title`

Cases:
1. [unauthenticated] When not `signed-in(visitor, now)`.
2. [unknown] When `item` names no item.
3. [owner] When `item.user` is not `visitor.session.user`.
4. [renamed] Otherwise:
   - Effect: the item has `title`.
   - Result: `item: /boards/model/item`, that item.
```

## Concurrency

- An operation is atomic: calls at the same time act as if one after
  the other, in some order. `technical.md` says how the code ensures
  it; review checks it, unless a test level covers it.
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
- `visitor: /accounts/model/visitor`
- `now: /time/model/instant`

Cases:
1. [unauthenticated] /accounts/operations/delete-account/unauthenticated applies.
2. [deleted] /accounts/operations/delete-account/deleted applies, and:
   - Effect: the bookings of `visitor.session.user` are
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
