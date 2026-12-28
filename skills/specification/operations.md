# Writing operations.md

## Logic

An operation is the only way to read or change the state, besides a
migration. It is a set of guarded cases: in a state, for some inputs, it
changes the state and gives a result. One that only reads has no effect,
and its cases say who may read what. With the model, the operations
define the possible safe behavior. Each case is a set of transitions,
labelled by the operation, the case and the inputs. Outside all its
guards, an operation has no transition: the interfaces answer.

Look for every way a call can turn out: refused, without effect, done.
What changes the effect, the result or, by the state, the answer is a case
of its own.

It acts on one instance of one part, at once: what it needs from another is
an input, already old when it arrives.
Then check each case against the invariants of the model: an effect that
could break one needs a guard, or a wider effect.

A case that does nothing adds no behavior, but gives a tag to a call. An
interface needs it to answer a refusal that depends on the state, e.g.
`[taken]`: it reads no state itself.

Sharing between operations:

- a condition, e.g. who may call: a definition of `model.md`, which the
  guard of each calls, in a case with the same tag;
- an effect: an operation of its own, which an `Effect:` runs.

## Form

```
Part:
- /common/technical/<part>

Initial state:
- [<tag>] <State before the first operation.>

## <Operation>

<What it is for, only if unclear.>

Refines:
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

Parts, only when the software has several:

- `Part:`, in the anonymous section, is that of all the operations of the
  document. When some are on another, `Default part:` takes its place, and
  each of these has its own `Part:`, first in its section.
- An operation reads and changes only the state of the instance that runs
  it: never "every browser". One that uses no state is a computation, and
  its `Part:` may have several items.
- A refinement, or an operation run by an effect, is on the part of the
  operation it is with.
- `Initial state:` gives that of each instance when it starts, for each
  state of the domain. It may use a value of another instance only when a
  channel gives it at the start: say whose it is, and cover its absence, e.g.
  "A tab starts with `display-language(<language>)` as its
  `display.language`, `<language>` being the `kept.language` of its browser as
  the page loads." A value that comes later is asked by a call at `start`.
- When it matters that a value from another part is still true, a guard
  compares it with the state. An identifier received may name nothing.

Cases:

- Numbered, read in order. `Otherwise`, a guard that always holds, is
  optional, and only the last one. A single case is unnumbered, with a
  guard or without: `- [<tag>] Effect: <change>.`
- A guard of several conditions is the first item of its case,
  `- When all of:` or `- When any of:`, its conditions under it. One of
  them may itself be a list, `any of:` or `all of:`.
- An input typed as an entity may name none: a case that uses the
  entity has a guard, or a case before it, that excludes this.
- What may have no value is read only where a guard gives it one, that of
  the case or of one above: `session.user` after a case for no
  session. In `all of:`, a condition may rely on those
  above it; in `any of:`, on their being false.
- A deleted entity has no field left to read: a result gives the values
  themselves, e.g. the text of the removed task.
- An input meets the invariants of its type: no case checks them again.
- An effect changes only the state of its domain. It changes another
  domain's by running an operation of that domain, which it depends on.
  A domain that depends on this one reacts by refining the operation.
- Effects and results read the state before the operation. The effects
  of a case apply together, on different data.
- An entity given in a result is as the effect leaves it.
- An effect that deletes an entity also names the change of each field that
  designates it, within what the model says of that field: `none`, another
  value, or its holder deleted too. It names nothing for a field that keeps
  the identity. In another domain, a refinement names the change. A case
  may instead refuse the deletion.
- What the human does not care about is left open: "any `<slug>` such
  that <condition>", which some value must always meet; or, wider, in
  general words, e.g. "some of the oldest sessions may be deleted".
- In partial mode, a case the human leaves open keeps the existing
  behavior, and says so in place of its effect and result:
  ``2. [above-999] When `number` is above 999: unspecified.``,
  `Otherwise: unspecified.`, or a last item `- Unspecified.` after a
  compound guard.

Calls:

- An operation reads the time only from an input `now`, and knows its
  caller only from an input, e.g. `session`. `now` is the clock of the
  instance.
- One that an actor of `security.md` can reach has a case saying who may
  run it.
- Calls at the same time act one after the other, and the last write
  wins. If the human cares, the operation takes the version seen as an
  input, with a case for a thing changed since.
- An operation called again, because the answer to its first run was lost,
  answers something true: e.g. a case `[held]` when the caller already has
  the slot, in place of `[taken]`.

Running an operation in an `Effect:` applies the effect of its matching
case; its result is not used. The operation run keeps the invariants
alone. Its inputs may name a new thing of the case, e.g. `<account>`,
which it does not find in the state before. The guard of the case ensures
that one case of the operation run applies.

## Refinements

A refinement is the share of another domain in the same operation: it
has the same name, in a domain depending on the operation's, and always
runs with it. E.g. deleting a user also deletes their bookings. It names
the same inputs and lists every case, in order, with its tag, by the path
of the case. It adds no case, input or result. It keeps the invariants of
its domain that read the state of the other: they hold after the
operation and all its refinements together.

- `[<tag>] <path> applies.` takes the case as it is, the only form for an
  `unspecified` one.
- `[<tag>] <path> applies, and:`, then an `Effect:` or a `Result:`:
  - adds changes of the state of its own domain;
  - or narrows a choice the case leaves open, within what the case
    allows, some value remaining. It may use the local names of the case.

In `accounts`, `[created]` gives a new user `<user>` "any `<slug>` such
that no user has it". In `associations`:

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

## Advice

- A refusal that depends only on the inputs, e.g. a divisor of 0, may be a
  case here, or a condition under `Invalid:` of the interfaces:
  - a case, when several interfaces give the same reason, or when a
    threat cites it;
  - `Invalid:`, when the reason only serves one interface, e.g. the
    message of a form.
- Better still, a narrower type of `model.md` leaves nothing to refuse,
  e.g. a /model/weight, over 0.
