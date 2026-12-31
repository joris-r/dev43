# migrations.md

How stored data of an earlier form reaches the current model. A
migration reads data of a model that no longer exists: it states that
form, as a difference, and the change that brings the data to the
model it was written for.

It is in the folder of the `model.md` whose stored data it changes, only
when that domain has a migration.

## Syntax

### Skeleton

One section per migration, named after the change, e.g. `## Name lines`:

```
## <Change>

Part:
- <part>

After:
- <path>

Earlier:
- <how the stored data differs from the model>

Cases:
1. [<tag>] When <condition on the stored data>:
   - Effect: <change of the stored data>.
2. [<tag>] Otherwise:
   - Effect: <change of the stored data>.
```

A migration with one case:

```
Cases:
- [<tag>] Effect: <change of the stored data>.
```

- `Part:` is there when the domain has states on several
  [parts](technical.md#parts).
- `After:` cites the migrations that run before this one, of its domain or of
  a domain its domain depends on.
- `Earlier:` states, one difference per item, how the stored data differs from
  the model the migration was written for. A field, a type or a value that this
  model no longer has is declared there with its type; a rename is a
  difference too:

  ```
  Earlier:
  - users have `email_verified_at`, a time or none.
  - sessions name `shared` as `public`.
  ```

### Grammar

The notation is the one of [README.md](README.md#grammar), as is `tag`;
`part` and `cases` are those of
[operations.md](operations.md#grammar). In `_migrations/`, each section
is a file, its title in place of the heading.

```
document    ::= { section }
section     ::= "## " <change> [ part ] [ after ] earlier cases
after       ::= "After:"       { "- " migration-path }
earlier     ::= "Earlier:"     { "- " <difference> }

migration-path
            ::= [ "/" <domain> ] "/migrations/" <section>
```

- `cases` has no `result`, no `run` and no `unspecified`.

## Well-formedness

The conditions on every document are in
[README.md](README.md#well-formedness); here are those of the migrations.

### [migrations]

- `migrations.md` is next to a `model.md`.
- A migration has `Earlier:`, then `Cases:`, in the form that
  `/specification/operations/operations` requires.
- It has `Part:` when its domain has states on several parts.
- It has no `Inputs:`, `Definitions:`, `Refines:` or `Result:`, and no
  `unspecified` case.
- It calls nothing, i.e. has no `name(...)` alone in its backticks, whether
  or not a definition has this name, and runs no operation.
- `After:` cites only migrations, with no cycle.
- In a domain, exactly one migration, the first, cites none of its own domain.

## Semantics

### Forms

- **Model:** the one a migration is written for, i.e. the model of the
  change that adds it.
- **Earlier form:** that model, changed by `Earlier:`; all it does not name is
  that model. It has its own states and its own invariants.

### Transitions

- A migration is a set of transitions from the states of the earlier form
  to the states of the model. Its label is the migration and the case.
- It changes only the stored data of its domain, in one instance of one part.
- The cases give them as those of an [operation](operations.md#transitions)
  do, with one difference: outside all the guards, the data stays as it
  is, since it already is of the model. No caller is there to be answered, and
  all stored data must reach the model.
- A guard reads the stored data as a whole, so that one case applies to
  all of it.
- The effects follow the rules of [an operation's](operations.md#effects):
  they read the data before, apply together, and leave what they do not name.
- A case may read `now`, the time the migration runs: one value for the whole
  migration.

### Order

- Stored data goes once through each migration it has not been through,
  in an order that `After:` allows, before any operation runs. The order of
  the sections says nothing.
- Each instance runs them for itself, when it is updated: until then the
  others may still hold and send the earlier form.
- A new state, from `Initial state:`, is of the model: it needs no
  migration.

### Released migrations

- A released migration is never edited: a mistake in it is fixed by a new
  migration.
- A later change of the model leaves it as written: its model is in the
  history.
- It writes out each rule in full, instead of calling a definition or running
  an operation: these can change later, and its meaning would change with
  them. A function of a language is also in prose: "the name in lower case",
  not `lower(name)`.

### Obligations

In the change that adds the migration:

- [migration] From every state of the earlier form, the state after is valid
  in the model, for its domain and those that depend on it, whichever case
  applies, and when none does. A change of the state, of a type or of an
  invariant, that a released state may break has its migration.
- [migration-order] Two migrations that `After:` leaves unordered give the
  same data in either order: neither reads or changes what the other changes.
- [migration-determined] A case fixes the state after it, but for the choices
  it leaves open.
- [migration-feasible] When a case applies, some state after is possible.
- [migration-state] Every value it reads is declared in `model.md` or in
  `Earlier:`, and every value it changes is of its domain.
- Its guards and its effects meet `/specification/well-defined`, on the data
  before: as in [an operation](operations.md#obligations), with the invariants
  of the earlier form.

### What a test establishes

- A case: from data of the earlier form, written directly, the state after it,
  before any later migration runs.
- The tests of a released migration are frozen with it.

## Advice

- A new migration comes after those whose result it reads, or else after the
  last one.
- What differs from one thing to another is in the effect, e.g. "each tool
  with a borrower is due in 14 days; each other tool has no due date".
- A step that reads what another leaves is a migration of its own, `After:`
  it.
- `technical.md` says how the migrations run, e.g. Alembic at start.

A web application where associations plan the shifts of their
members:

```
# Core: migrations

## Name trim

Earlier:
- names may have blank characters at their ends.

Cases:
- [trimmed] Effect: each association's name becomes its trimmed form.

## Name lines

After:
- /core/migrations/name-trim

Earlier:
- names may hold line breaks.

Cases:
- [lines] Effect: each association's name has each run of blank
  characters holding a line break replaced by one space, or becomes
  its slug when that leaves it blank.

## Session sharing

After:
- /core/migrations/name-trim

Earlier:
- sessions have no `shared` nor `created_at`.

Cases:
- [existing] Effect: each session is not shared, and created `now`.
```
