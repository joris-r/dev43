# operations.md

With [model.md](model.md), the possible safe behavior: how the state
may change, and what each change gives back. An operation takes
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
  depending on the case's one extends the case's operation.
  So all that can change the state of a domain is in that domain, its
  extensions of other domains' operations included.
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
- Refinement: an extension refines the operation it extends, as
  [Extension](#extension) says.

## Definitions

- The rules of every definition are in
  [the shared rules](README.md#definitions).
- A condition shared by several operations is a definition of
  `model.md`, which their guards name.

## Concurrency

- An operation is atomic: calls at the same time act as if one after
  the other, in some order. `technical.md` says how the code ensures
  it; review checks it, unless a test level covers it.
- The last write wins, unless the human cares: then the operation
  takes the version seen as an input, and a case of its own covers
  an item changed since.

## Security

- An operation an actor of `security.md` reaches across a boundary
  has a case saying who may run it, its own or inherited by an
  extension: ``[owner] When the item is not the user's.``
- A mitigation shared by several operations is an operation they
  extend; the threat cites its case.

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

## Extension

An extension is declared by `Extends:`, the path of the operation
it extends. It is a refinement
of the operation it extends: what is true after every possible run of
that operation is true after every run of the extension, the
state and the results the extension adds left aside. So it may narrow
a choice, e.g. a `free` case, and where the operation it extends does
nothing, it does nothing to that operation's state.
Every operation can be extended, and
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

## Same-name extension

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

## New-name extension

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
