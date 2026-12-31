# model.md

The data model: the types of all the data of the software. They set
what it can express: everything it stores, receives, computes or
returns is a value of one of these types.

Data is stored, or it flows: it enters, leaves, or is computed on the
way. What a domain stores is its state.

What a screen holds, e.g. a text being typed, is also data, but is in the
`View:` of [ui.md](ui.md): the model has only what outlives the screen, or
follows a rule of the domain.

## Syntax

### Skeleton

Each section defines a type or a state. A type, here a product, made of
fields:

```
## <Type>

<What it is.>

Fields:
- `<field>: <type>`, <meaning>.

Invariants:
- [<tag>] <Invariant.>

Definitions:
- [<name>] `<name>(<argument>: <type>, ...): <type>`: <rule>.
```

The clause of the shape, `Fields:` here, is one of:

- `Fields:`, for a product, the type of a value;
- `Entity:`, the same list, for a product with an identity of its own;
- `One of:`, for a sum, one of its variants, each a name, alone or with a
  type for its data: `` - `cash` `` or `` - `card: /model/card` ``. A product
  variant has a section of its own;
- `Subset of:`, for the values of another type that meet the
  invariants: `` - `string` ``;
- `State:`, the same list as `Fields:`, for a state: what the domain stores.
  With several [parts](technical.md#parts), a domain has one state per part
  where it keeps data, and `Part:` says which.

The anonymous section is empty.

### States

A state is named like a type: the project chooses the name. A domain with one
state usually names it after itself, or `State` at the top level, and puts it
first. Here `accounts` has a state on the server, and one on the browser:

```
## Accounts

Part:
- /common/technical/server

State:
- `users: set of /accounts/model/user`
- `sessions: set of /accounts/model/session`

## Kept session

Part:
- /common/technical/browser

State:
- `token: optional string`, that of the session it was given.
```

A domain that stores nothing says so, in its first section:

```
## Time

Stores nothing.
```

A domain without a `model.md` stores nothing and defines no type.

### Types

A type is named, anonymous or a base type:

- a named type has a section of `model.md`, and is used by its path,
  e.g. `/model/language`. It may have a meaning, invariants and definitions;
- an anonymous type is written where it is used: `one of a, b, c`,
  `optional T`, `set of T`, `list of T`, `map from T to U`;
- the base types are `integer`, `decimal`, `string`, `boolean`, `date`,
  `time`.

### Grammar

The notation is the one of [README.md](README.md#grammar), as are `tag` and
`section-path`. In `_model/`, each section is a file, its title in place of
the heading.

```
document    ::= ( "## " <name> "Stores nothing."
                | state { state } ) { section }
state       ::= "## " <name>
                [ part ] stored [ invariants ] [ definitions ]
part        ::= "Part:"        "- /common/technical/" <part>
stored      ::= "State:"       field { field }
section     ::= "## " <type name>
                shape [ invariants ] [ definitions ]
shape       ::= fields | entity | variants | subset

fields      ::= "Fields:"      field { field }
entity      ::= "Entity:"      field { field }
field       ::= "- `" <field> ": " type "`" [ ", " <meaning> "." ]
variants    ::= "One of:"      variant { variant }
variant     ::= "- `" <variant> [ ": " type ] "`" [ ", " <meaning> "." ]
subset      ::= "Subset of:"   "- `" type "`"
invariants  ::= "Invariants:"  { "- [" tag "] " <invariant> }
definitions ::= "Definitions:" { "- [" tag "] `" signature "`: " <rule> }

signature   ::= <name> "(" [ argument { ", " argument } ] "): " type
argument    ::= <argument> ": " type

type        ::= section-path | anonymous | base
anonymous   ::= "one of " <variant> { ", " <variant> }
              | "optional " type | "set of " type | "list of " type
              | "map from " type " to " type
base        ::= "integer" | "decimal" | "string" | "boolean"
              | "date" | "time"
```

- A `state` may come after a `section`; first is best.
- A variant has no tag: a test of the values of a sum cites its section, e.g.
  `/model/language`.

## Well-formedness

The conditions on every document are in
[README.md](README.md#well-formedness); here are those of the model.

### [model]

- Each type or state has one shape, each field and variant as the grammar
  says.
- Each invariant has a tag, and a tag is only in `Invariants:` or
  `Definitions:`.
- A path used as a type is a section of a `model.md`.
- A domain with a `model.md` has a section with `State:`, or a first section
  with only the description `Stores nothing.`, any section in `_model/`.
- The name of a state is unique among its domain and those it depends on.
- `Part:` is only on a state, and names a part. With several parts, each state
  has it, and no two states of a domain have the same.
- Each entity is held in one of the fields of a state of its domain, other
  than as the key of a map.

## Semantics

### Values

Taken as given: the integers, the decimal numbers, the texts, the days of the
calendar, the points in time, and the identities, as many as needed, each
different from the others.

- `integer` and `decimal` are exact and have no bound. A `string` is
  any text, the empty one included. A `date` is a day of the calendar,
  without a time zone; a `time` is a point in time, the same
  everywhere.
- `optional T` is a value of `T`, or none. A `set of T` has no order
  and holds a value once; a `list of T` has an order and may repeat
  one; a `map from T to U` has one `U` for each `T` it holds. All are
  finite.
- A product is one value per field; a sum, one variant, with its
  data if it has any; a subset, a value of the type it is a subset of.
- An [entity](#entities) is an identity.
- An invariant of a type, entities aside, is part of it: a value that breaks
  one is not of the type.
- A type may use itself, e.g. in a `list of` or in a variant. Its values are
  built from smaller ones, in a finite number of steps.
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

### Entities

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
- An entity lives in the part whose state holds it. Any other type is a
  value, and may be anywhere. On another part, a value of an entity type is a
  copy: its identity, and its fields as they were when the message left. The
  entity may have changed since, or be gone.

### State

- **State** of an instance: the value of each field of the state that each
  domain has on its part, and, for each entity that exists there, the value of
  each of its fields. All the instances of a part have the same types, each
  its own values. With one part, it is the state of the software.
- A state is valid when every value in it is of its type and every
  invariant holds. Each instance is always in a valid state.

### Invariants

- An invariant of a type is true of all its values, stored or flowing; that
  of an entity, while the entity exists.
- An invariant of a state may relate everything the domain stores in one
  instance.
- An invariant of a state or of an entity is true at all times. It reads one
  state alone, never a change from one to the next.
- An invariant of a domain reads its state and those of the domains it
  depends on, in one instance of one part. What relates two parts, or two
  instances, is no invariant: it can be the goal of a
  [protocol](protocols.md).

### Obligations

- Each invariant meets `/specification/well-defined`.
- `/specification/well-founded` also holds between types and definitions: an
  invariant of a type calls no definition that takes or returns a value of
  that type, directly or through another. The values of the type would rest on
  the definition, and the definition on them. It gives the fields instead:
  `valid-slot(start, end)`, not `valid-slot(booking)`. An invariant of an
  entity or of a state may, as an identity is there before any invariant.
- [references] When an entity can be deleted, the model says what becomes of
  each field that designates it. E.g. for the `owner` of a task:
  - the task is deleted with its owner: an invariant, "`owner` exists";
  - the task stays without an owner:
    `owner: optional /accounts/model/user`, "none once the user is
    deleted";
  - the task keeps the identity: the meaning says "may be deleted", and
    its fields are read only where it exists.

  The model only says what may be. The operation that deletes names each
  change, as [operations.md](operations.md#effects) says.

### What a test establishes

- An invariant: it holds in the state after each operation test, by one check
  that cites its path.
- A definition: its value in each of its cases, by its own tests, or by those
  of the statements that use it, which then cite its path too.

## Advice

- An anonymous type that needs a meaning, an invariant or a definition
  becomes a named one.
- A definition goes in the section of a type it takes or returns.
- The project chooses the life of its entities, e.g. deleted, archived or
  kept. When a user is archived, never deleted, the `owner` of a task always
  exists.

The model of a list of tasks:

```
## State

State:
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

When a task is to be done.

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
