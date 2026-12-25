# model.md

The data model: the types of all the data of the software. They set
what it can express: everything it stores, receives, computes or
returns is a value of one of these types.

Data is stored, or it flows: it enters, leaves, or is computed on the
way. What a domain stores, when it stores anything, is one type, its
state. It is the first section, named after the domain; at the top
level, `State`.

The properties of `model.md` are invariants, each on a type. An
invariant of a type is true of all its values, stored or flowing. An
invariant of the state type is thus true of the state at all times,
and may relate everything the domain stores.

## Skeleton

Each section defines a type, in one of four shapes. The first is a
product, made of fields:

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

The three others have another clause in place of `Fields:`:

- `Entity:`, the same list, for a product with an identity of its own;
- `One of:`, for a sum, one of its variants:
  `` - `<variant>`, <meaning>. `` or
  `` - `<variant>: <type>`, <meaning>. ``;
- `Subset of:`, for the values of another type that meet the
  invariants: `` - `<type>` ``.

Rules of the form:

- A type, a field or a variant states its meaning, unless its name
  makes it obvious: then `Meaning:` is left out, and a field's line ends
  after its type.
- The clauses are in this order: `Meaning:`, one of `Fields:`,
  `Entity:`, `One of:` or `Subset of:`, then `Invariants:` and
  `Definitions:`, each only when needed.
- A variant of a sum is a name, alone or with a type for its data, e.g.
  `cash` or `card: /model/card`; a product variant has a section of its
  own.
- A variant has no tag: a test of the values of a sum cites its
  section, e.g. `/model/language`.
- The anonymous section holds only `Statements:`, when needed.

## Types

A type is named, anonymous or a base type.

- A named type has a section of `model.md`, and is used by its path,
  e.g. `/model/language`. It has a meaning, and may have invariants and
  definitions.
- An anonymous type is written where it is used: `one of a, b, c`,
  `optional T`, `set of T`, `list of T`, `map from T to U`.
- The base types are `integer`, `decimal`, `string`, `boolean`, `date`,
  `time`.
- An anonymous type that needs a meaning, an invariant or a definition
  becomes a named one.

## Entities

An entity is a thing with an identity: it stays the same one while its
fields change, and two with the same fields are still two.

- A value of an entity type is an identity. The state gives the fields
  of each entity, read with a dot.
- An entity exists while the state of its domain contains it, e.g. in
  `users: set of /accounts/model/user`.
- Any other field of that type designates the entity: it sees its
  changes. It is in the same domain, or in one that depends on it.
- The identity is not a field. An `id` that is shown or sent is a field
  like another, with an invariant: no two entities have the same.
- Once an entity is deleted, its identity may remain in other fields,
  but it has no fields to read.

The project chooses the life of its entities, e.g. deleted, archived or
kept. When an entity can be deleted, the model says what becomes of each
field that designates it. For example, for the `owner` of a task:

- the task is deleted with its owner: an invariant, "`owner` exists";
- the task stays without an owner:
  `owner: optional /accounts/model/user`, "none once the user is
  deleted";
- the task keeps the identity: the meaning says "may be deleted", and
  its fields are read only where it exists;
- the user is archived, never deleted: `owner` always exists.

## Invariants

- An invariant of a type is part of it: a value that breaks one is not
  of the type.
- An invariant of the state, or of an entity that exists, is true at all
  times. It reads one state alone, never a change from one to the next.
- An invariant of a domain reads its state and those of the domains it
  depends on.
- An invariant is well-defined, as a [definition](README.md#definitions)
  is.
- An invariant goes in the `Invariants:` clause of its type, with a tag.

## Definitions

A definition names a value computed from others, e.g.
`expired(session, now)`. It is a total and well-defined function of its
arguments: it stores nothing and changes nothing.

- It goes in the section of a type it takes or returns.
- Its rules are the same in every document:
  [the shared rules](README.md#definitions).

## Grammar

Notation: `::=` defines, `|` separates choices, `[ x ]` is optional,
`{ x }` repeats zero or more times, `"…"` is fixed text, `<…>` is free
text. Nesting is by indentation. In `_model/`, each section is a file,
its title in place of the heading.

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

type        ::= section-path | anonymous | base
anonymous   ::= "one of " <variant> { ", " <variant> }
              | "optional " type | "set of " type | "list of " type
              | "map from " type " to " type
base        ::= "integer" | "decimal" | "string" | "boolean"
              | "date" | "time"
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
- A product is one value per field; a sum, one variant, with its
  data if it has any; a subset, a value of the type it is a subset of
  that meets its invariants.
- Two values are equal when they are the same: products field by
  field, entities by identity.

### Building and reading values

A value is built and read in prose or in the notation, whichever reads
best.

- A `boolean`: `true` or `false`, or a condition, e.g. "`d` is before
  `today`".
- A product:
  - built: "a box of 2.5 kg, 40 × 30 × 20 cm", or
    `{weight: 2.5, length: 40, width: 30, height: 20}`;
  - read: "the weight of the box", or `box.weight`.
- An entity:
  - built: "a new account with `email`", in prose only;
  - read: as a product.
- A sum:
  - built: "a letter", or `letter`; "a box of 2.5 kg, ...", or
    `box: {weight: 2.5, ...}`;
  - read: "a box whose weight is over 30", or "`parcel` is `box: b` and
    `b.weight` > 30", where `b` names the data of the variant.
- A subset: built and read as the type it is a subset of; the value
  meets the invariants.
- An `optional T`:
  - built: "none", or `none`; otherwise, a value of `T`;
  - read: "there is no rate", or "`rate` is `none`"; otherwise, as a
    `T`.
- A list, a set, a map:
  - built: "`todo`, then `doing`", or `[todo, doing]` for a list,
    `{todo, doing}` for a set, `{eu: 5, world: 12}` for a map;
  - read: by their items, e.g. "every task of the list"; for a map,
    "the price for `zone`", or `prices[zone]`.

The data of a variant is read only where the value is known to be that
variant, the value of an `optional` only where there is one, and the
fields of an entity only where it exists. A definition by variant has an
item for each:

```
- [too-large] `too-large(parcel: /model/parcel): boolean`:
  - `letter`: `false`;
  - `box: b`: `b.length` > 120;
  - `tube: t`: `t.length` > 150 or `t.diameter` > 20.
```

### State

- **State:** the value of each field of the state type of every
  domain, and, for each entity that exists, the value of each of its
  fields.
- A state is valid when every value in it is of its type and every
  invariant holds. The software is always in a valid state.

## Example

The model of a list of tasks:

```
## State

Fields:
- `users: set of /model/user`
- `tasks: set of /model/task`

Invariants:
- [one-email] Two users have different emails.

## User

Entity:
- `email: /model/email`
- `language: one of french, english`

## Task

Entity:
- `title: string`
- `owner: optional /model/user`, who does it; none once the user is
  deleted.
- `due: /model/due`

Invariants:
- [title] `title` is not empty.

## Due

Meaning:
- When a task is to be done.

One of:
- `someday`
- `day: date`
- `period: /model/period`, on any of its days.

Definitions:
- [late] `late(due: /model/due, today: date): boolean`:
  - `someday`: `false`;
  - `day: d`: `d` is before `today`;
  - `period: p`: `p.end` is before `today`.

## Period

Fields:
- `start: date`
- `end: date`

Invariants:
- [order] `start` is not after `end`.

## Email

Subset of:
- `string`

Invariants:
- [form] One `@`, at most 254 characters, trimmed, in lower case.

Definitions:
- [normal-email] `normal-email(text: string): string`: `text` trimmed
  and in lower case.
```
