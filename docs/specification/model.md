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
    `time`;
  - an enumeration: `one of a, b, c`;
  - built from another type: `optional T`, `set of T`, `list of T`,
    `map from T to U`.
- A variant of a sum is a name, with a type when it carries data; a
  product variant has a section of its own. `one of a, b, c` is the
  short form of a sum whose variants carry nothing.
- A variant has no tag: a test of the values of a sum cites its
  section, e.g. `/model/language`.

## Entities

- An entity's fields are under `Entity:`. It has an identity of its
  own: two entities with the same fields are still two.
- The state of its domain holds it, in one field or several, whose
  meaning says what each holds. A field typed as an entity designates
  one, it does not copy it.
- A field reaches an entity of its domain, or of a domain it depends
  on.
- The project chooses the life of its entities, e.g. whether one is
  deleted, archived or kept.

## Invariants

- An invariant holds in every state and reads one state alone.
- The invariants of a type are its validity: a value breaking one is
  not of the type.
- The invariants of a type are in its `Invariants:` clause, after its
  fields or the type it is a subset of.

## Definitions

- The rules of every definition are in
  [the shared rules](README.md#definitions).
- A condition shared by several operations is a definition of
  `model.md`, which their guards name.

## Grammar

The notation is the one of [ui.md](ui.md#grammar). In `_model/`, each
section is a file, its title in place of the heading.

```
document    ::= [ statements ] [ state ] { section }
state       ::= "## " <domain, or State at the top level>
                [ meaning ] fields [ invariants ] [ definitions ]
section     ::= "## " <type name>
                [ meaning ] shape [ invariants ] [ definitions ]
shape       ::= fields | entity | variants | subset

meaning     ::= "Meaning:"     "- " <meaning> { "- " <meaning> }
fields      ::= "Fields:"      field { field }
entity      ::= "Entity:"      field { field }
field       ::= "- `" <field> ": " type "`" [ ", " <meaning> ] "."
variants    ::= "One of:"      variant { variant }
variant     ::= "- `" <variant> [ ": " type ] "`" [ ", " <meaning> ] "."
subset      ::= "Subset of:"   "- `" type "`"
invariants  ::= "Invariants:"  { "- [" tag "] " <invariant> }
definitions ::= "Definitions:" { "- [" tag "] `" signature "`: " <rule> }
statements  ::= "Statements:"  { "- " [ "[" tag "] " ] <statement> }

signature   ::= <name> "(" [ argument { ", " argument } ] "): " type
argument    ::= <argument> ": " type

type        ::= section-path | base | enumeration
              | "optional " type | "set of " type | "list of " type
              | "map from " type " to " type
base        ::= "integer" | "decimal" | "string" | "boolean"
              | "date" | "time"
enumeration ::= "one of " <variant> { ", " <variant> }
section-path
            ::= [ "/" <domain> ] "/model/" <section>
```

- `state` is there when the domain stores anything.
- `statements` may also be in a section, at any place in it.
- The `.` that ends a field or a variant is left out when it has no
  meaning.
- The tag of a definition is the name of its signature.

## Semantics

### Values

- `integer` and `decimal` are exact and have no bound. A `string` is
  any text, the empty one included. A `date` is a day of the calendar,
  without a time zone; a `time` is a point in time, the same
  everywhere.
- `optional T` is a value of `T`, or none. A `set of T` has no order
  and holds a value once; a `list of T` has an order and may repeat
  one; a `map from T to U` has one `U` for each `T` it holds. All are
  finite.
- A product is one value per field; a sum, one variant, with its value
  when it carries one; a subset, a value of the type it is a subset of
  that meets its invariants.
- Two values are equal when they are the same: products field by
  field, entities by identity.

### State

- **State:** the value of each field of the state type of every
  domain, and, for each entity they hold, the value of each of its
  fields.
- A dot on an entity reads its field in a state: the same
  `visitor.session` may differ from one state to another.
- A state is valid when every value in it is of its type and every
  invariant holds. The software is always in a valid state.

### Invariants

- An invariant of the state type is about the state; one of an entity,
  about each entity held; one of another type, about each value of it,
  wherever it is: in the state, an input, a result.
- An invariant of a domain reads its state and those of the domains it
  depends on.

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
