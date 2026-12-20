# Writing model.md

## Logic

The model is all the data, and what is true of it in every state.
Everything else is judged against it, so a rule placed here protects
every operation at once, and a mistake here costs the most.

Prefer a type that makes a wrong state impossible to write, when it
stays as easy to read; otherwise, an invariant. What is true of one call
only belongs to the cases of its operation.

## Form

```
## <Type>

Meaning:
- <What it stands for.>

Fields:
- `<field>: <type>`, <meaning>.

Invariants:
- [<tag>] <What holds of every value.>

Definitions:
- [<name>] `<name>(<argument>: <type>): <type>`: <rule>.
```

In place of `Fields:`, one of:

- `Entity:`, the same list, for a thing with an identity of its own: two
  with the same fields are still two;
- `One of:`, for variants: `` - `<variant>`, <meaning>. `` or
  `` - `<variant>: <type>`, <meaning>. ``;
- `Subset of:`, for the values of one type that meet the invariants:
  `` - `<type>` ``.

A type is the path of a section of a `model.md`; `integer`, `decimal`,
`string`, `boolean`, `date`, `time` (a point in time);
`one of a, b, c`; `optional T`, `set of T`, `list of T`,
`map from T to U`.

## Constraints

- When the domain stores anything, its first section is the state,
  named after the domain, `State` at the top level: one type holding
  everything the domain stores. A type outside it, e.g. a result, is
  declared too.
- Each entity is held in a field of the state of its domain. Any other
  field typed as an entity refers to one held there, in its domain or
  one it depends on; `optional` when it may refer to none.
- An invariant reads one state alone, never a change from one state to
  the next.
- A type, a field or a variant states its meaning, unless its name makes
  it obvious.
- A variant has no tag.
- A condition several operations share is a definition here.
