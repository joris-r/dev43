# Writing operations.md

## Logic

An operation is the only way to read or change the state, besides a
migration. It is a set of guarded cases: in a state, for some inputs, it
changes the state and gives a result. One that only reads has no effect,
and its cases say who may read what. With the model, the operations
define the possible safe behavior: outside all its guards, an operation
changes nothing and returns nothing, however it is called.

Look for every way a call can turn out: refused, without effect, done.
What changes the effect, the result or the answer is a case of its own.
Then check each case against the invariants of the model: an effect that
could break one needs a guard, or a wider effect.

A case that does nothing adds no behavior, but gives a tag: write it
when a test or an interface has to cite that call.

Sharing between operations:

- a condition: a definition of `model.md`;
- an effect: an operation of its own, which an `Effect:` runs;
- leading cases, e.g. who may call: an operation the others extend.

## Form

```
Initial state:
- [<tag>] <State before the first operation.>

## <Operation>

Purpose:
- <Only if unclear.>

Extends:
- <path of an operation>

Inputs:
- `<name>: <type>`

Definitions:
- [<name>] `<name>(<argument>: <type>): <type>`: <rule>.

Cases:
1. [<tag>] When <condition>.
2. [<tag>] When <condition>:
   - Result: `<name>: <type>`, <value>.
3. [<tag>]
   - When any of:
     - <condition>;
     - <condition>.
   - Result: `<name>: <type>`, <value>.
4. [<tag>] Otherwise:
   - Effect:
     - <change of the state>;
     - runs <operation> with `<input>`, `<input>`.
   - Result: `<name>: <type>`, <value>.
```

## Constraints

Cases:

- Numbered, read in order. `Otherwise`, a guard that always holds, is
  optional, and only the last one. A single case is unnumbered, with a
  guard or without: `- [<tag>] Effect: <change>.`
- An input typed as an entity may name none: a case that uses the
  entity has a guard, or a case before it, that excludes this.
- An input meets the invariants of its type: no case checks them again.
- An effect changes only the state of its domain. It changes another
  domain's by running an operation of that domain, which it depends on.
  A domain that depends on this one reacts by extending the operation.
- Effects and results read the state before the operation. The effects
  of a case apply together, on different data.
- An entity given in a result is as the effect leaves it.
- An effect that deletes an entity says what becomes of what refers to
  it, unless the model does: cleared, deleted too, kept, or a case
  refuses. In another domain, a same-name extension says it.
- What the human does not care about is left open: "any `<slug>` such
  that <condition>", which some value must always meet; or
  `Effect: free.`, `Result: free.`: anything keeping the invariants.
- In partial mode, a case the human leaves open keeps the existing
  behavior, and says so in place of its effect and result:
  ``2. [above-999] When `number` is above 999: unspecified.``,
  `Otherwise: unspecified.`, or a last item `- Unspecified.` after a
  compound guard.

Calls:

- An operation reads the time only from an input `now`, and knows its
  caller only from an input, e.g. `visitor`.
- One that an actor of `security.md` can reach has a case saying who may
  run it, its own or inherited.
- Calls at the same time act one after the other, and the last write
  wins. If the human cares, the operation takes the version seen as an
  input, with a case for a thing changed since.

Running an operation in an `Effect:` applies the effect of its matching
case; its result is not used. The operation run keeps the invariants
alone. Its inputs may name a new thing of the case, e.g. `<account>`,
which it does not find in the state before.

## Extensions

An extension refines an operation: where an inherited case applies, it
does at least the same, and outside all the guards of the operation it
extends, it does nothing either. To leave room for cases of extensions,
an operation writes a `free` case. An extension names again every input, with its type or a
wider one, and lists every inherited case, in order, with its tag, by
the path of the operation that states it.

- `[<tag>] <path> applies.` takes the case as it is, the only form for an
  `unspecified` one. `[<tag>] <path> applies, and:`, then an `Effect:`,
  adds changes of the state of another domain than the operation
  extended.
- **With the same name**, in a domain depending on the operation's: that
  domain's share of the same event, e.g. deleting a user also deletes
  their bookings. It adds effects, and no case, input or result. It keeps
  the invariants linking the two domains.
- **With a new name**: a new operation. Its own cases, with new tags,
  follow the inherited ones and replace an inherited free case. It may
  add inputs and results; only its own cases read a new input.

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
3. [other] Otherwise:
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
3. [renamed] Otherwise:
   - Effect: the item has `title`.
   - Result: `item: /boards/model/item`, that item, with `title`.
```
