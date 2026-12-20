# model.md

All the data, and only the data. The state of a domain, when it stores
anything, is one type: everything the domain stores. It is the first
section, named after the domain; at the top level, `State`. A type
outside that state, e.g. the result of an operation, is data too.

The properties of `model.md` are invariants: true of every value, in
every state. A property of one operation, e.g. which values it
returns, is in its cases.

The other documents are judged against the model, so a rule stated here
protects every operation at once, and a mistake here costs the most.
Prefer a type that makes a wrong state impossible to write, when it
stays as easy to read; otherwise, an invariant.

## Skeleton

Each section defines a type, in one of four shapes. A type, a field
or a variant states its meaning, unless its name makes it obvious:
then `Meaning:` is left out, and a field's line ends after its type.

A product, made of fields:

```
## <Type>

Meaning:
- <Meaning.>

Fields:
- `<field>: <type>`, <meaning>.

Invariants:
- [<tag>] <Invariant.>

Definitions:
- [<name>] `<name>(<argument>: <type>, ...): <type>`: <rule>.
```

An entity, a product with an identity of its own:

```
## <Type>

Meaning:
- <Meaning.>

Entity:
- `<field>: <type>`, <meaning>.

Invariants:
- [<tag>] <Invariant.>

Definitions:
- [<name>] `<name>(<argument>: <type>, ...): <type>`: <rule>.
```

A sum, one of its variants:

```
## <Type>

Meaning:
- <Meaning.>

One of:
- `<variant>`, <meaning>.
- `<variant>: <type>`, <meaning>.

Invariants:
- [<tag>] <Invariant.>

Definitions:
- [<name>] `<name>(<argument>: <type>, ...): <type>`: <rule>.
```

A subset of another type, by its invariants:

```
## <Type>

Meaning:
- <Meaning.>

Subset of:
- `<type>`

Invariants:
- [<tag>] <Invariant.>

Definitions:
- [<name>] `<name>(<argument>: <type>, ...): <type>`: <rule>.
```

- The clauses are in this order: `Meaning:`, one of `Fields:`,
  `Entity:`, `One of:` or `Subset of:`, then `Invariants:` and
  `Definitions:`, each only when needed.
- The anonymous section holds only `Statements:`, when needed.

## Types

- A type is one of:
  - the path of a section of `model.md`;
  - a base type: `integer`, `decimal`, `string`, `boolean`, `date`,
    `time`, a point in time;
  - an enumeration: `one of a, b, c`;
  - built from another type: `optional T`, `set of T`, `list of T`,
    `map from T to U`.
- A variant of a sum is a name, with a type when it carries data; a
  product variant has a section of its own. `one of a, b, c` is the
  short form of a sum whose variants carry nothing.
- A variant has no tag: a test of the values of a sum cites its
  section, e.g. `/model/language`.

## Entities

- An entity's fields are under `Entity:`. It has an identity of its own:
  two entities with the same fields are still two.
- An entity is held in the state type of its domain; any other field
  typed as an entity refers to one held there.
- A reference names an entity of the state; with `optional`, it may
  name none.
- Deleting an entity leaves no reference to it: an optional reference
  to it names none.
- A reference reaches an entity of its domain, or of a domain it
  depends on.
- An input typed as an entity may name none: a case of the operation
  covers it.

## Invariants

- An invariant holds in every state and reads on one state alone.
- The invariants of a type are its validity: a value breaking one is
  not of the type.
- The invariants of a type are in its `Invariants:` clause, after its
  fields or the type it is a subset of.

## Definitions

- The rules of every definition are in
  [the shared rules](README.md#definitions).
- A condition shared by several operations is a definition of
  `model.md`, which their guards name.

## Example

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
