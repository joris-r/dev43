# Writing model.md

## Logic

The model is the types of all the data, stored or flowing, and their
invariants. An invariant of a type is true of all its values; one of a
state, of that state at all times.

With several parts (see [technical.md](technical.md)), a state is what the
domain stores on one of them. Decide first where each piece of data is: what
one part has of another's data is a copy, already old.

## Form

```
## <Domain>

Part:
- /common/technical/<part>

State:
- `<field>: <type>`, <meaning>.

## <Type>

<What it stands for, unless its name says it.>

Fields:
- `<field>: <type>`, <meaning>.

Invariants:
- [<tag>] <What holds of every value.>

Definitions:
- [<name>] `<name>(<argument>: <type>, ...): <type>`: <rule>.
```

A section with `State:` holds what the domain stores. The project names it,
usually after the domain, `State` at the top level, and puts it first. With
several parts, there is one per part where the domain keeps data, e.g.
`Accounts` on the server and `Kept session` on the browser, each with its
`Part:`; with one part, there is no `Part:`. A domain that stores nothing
says so in the description of its first section, `Stores nothing.` Each
clause is there only when needed.

In place of `Fields:`, one of:

- `Entity:`, the same list, for a thing with an identity of its own: two
  with the same fields are still two;
- `One of:`, for variants: `` - `<variant>`, <meaning>. `` or
  `` - `<variant>: <type>`, <meaning>. ``;
- `Subset of:`, for the values of one type that meet the invariants:
  `` - `<type>` ``.

A type is one of:

- named: the path of a section of a `model.md`;
- anonymous, written where it is used: `one of a, b, c`, `optional T`,
  `set of T`, `list of T`, `map from T to U`;
- a base type: `integer`, `decimal`, `string`, `boolean`, `date`, `time`
  (a point in time).

An anonymous type that needs a meaning, an invariant or a definition
becomes a named one, e.g. `one of a, b, c` whose variants have data or a
meaning to state becomes a section with `One of:`.

A value is built and read in prose, or in a notation when it reads
better: `{weight: 2.5, length: 40}`, `letter`, `box: {weight: 2.5}`,
`none`, `[a, b]` for a list, `{a, b}` for a set, `{eu: 5, world: 12}` for
a map; `box.weight`, `prices[zone]`, and "`parcel` is `box: b`", where
`b` names the data of the variant. A definition by variant has an item
for each.

## Constraints

- A type outside the states, e.g. a result, is declared too.
- What a screen holds, e.g. a text being typed, is in the `View:` of `ui.md`.
  The model has only what outlives the screen, or follows a rule of the
  domain.
- The name of a state is unique among the domain and those it depends on. A
  field of it is read from that name, in lower case, with hyphens for
  spaces: `accounts.users`, `kept-session.token`.
- A field of a state holds each entity; any other field of that type, in
  this domain or one depending on it, designates it: `optional` when there
  may be none.
- When an entity can be deleted, the model says what becomes of each
  field that designates it, by an invariant, an `optional` or its meaning,
  e.g. "may be deleted". The operation names the change, within that.
- On another part, a value of an entity type is a copy: its identity, and
  its fields as they were when the message left.
- A type may use itself, e.g. in a `list of` or a variant: its values are
  built from smaller ones, in a finite number of steps.
- An invariant of a type calls no definition that takes or returns a value of
  that type, directly or through another: give it the fields,
  `valid-slot(start, end)`, not `valid-slot(booking)`. That of an entity or
  of a state may.
- An invariant reads one state alone, never a change from one state to
  the next, and only data of one instance of one part. What relates two
  parts is the goal of a protocol (see [protocols.md](protocols.md)).
- A field or a variant states its meaning, unless its name makes it obvious.
- The data of a variant is read only where the value is known to be that
  variant; the value of an `optional`, only where there is one; the
  fields of an entity, only where it exists.

## Advice

- The other documents are judged against the model: a rule placed here
  protects every operation at once, and a mistake here costs the most.
- Prefer a type that makes a wrong state impossible to write, when it
  stays as easy to read; otherwise, an invariant.
- What is true of one call only belongs to the cases of its operation.
- `Entity:` when other data must designate it and see its changes, or
  when two with the same fields are still two; otherwise `Fields:`: each
  place holds its own copy.
- A value computed from others is a definition, not a field: a field
  could disagree with them.
- An invariant goes on the narrowest type that can state it; on the
  state only when it links several of its values.
- Several `optional` fields valid only in some combinations are a
  `One of:`, each variant with its own data.
- A condition several operations share is a definition here.
