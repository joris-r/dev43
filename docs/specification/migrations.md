# migrations.md

How stored data of an earlier form reaches the current model. A
migration reads data of a model that no longer exists: it states that
form, as a difference, and the change that brings the data to the
model it was written for.

## Skeleton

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

- One `##` section per migration, named after the change, e.g.
  `## Name lines`.
- `Part:`, `After:`, `Earlier:`, then `Cases:`, in this order; `After:` on
  every migration but the first of its domain, `Part:` when the domain has
  states on several [parts](technical.md#parts).

## Where it lives

- In the folder of the `model.md` whose stored data it changes, only
  when that domain has a migration.
- A migration changes only the stored data of its domain, in one instance of
  one part. Each instance runs it for itself, when it is updated: until then
  the others may still hold and send the earlier form.

## After

- `After:` cites the migrations that run before this one, one per
  item.
- It cites migrations of its domain or of a domain its domain depends
  on.
- In a domain, exactly one migration cites none of its own domain: the
  first. Every other one cites at least one, so that each is ordered
  after the first; a new migration cites the ones whose result it
  reads, or else the last one.
- The migrations form a DAG: no cycle. Their order is free beyond
  what `After:` states; the order of the sections carries none.

## Earlier

- Every migration has its `Earlier:`.
- `Earlier:` states, one difference per item, only how the stored data
  differs from the model the migration was written for; all it does not
  name is that model.
- A field, a type or a value that model no longer has is declared
  there with its type:

  ```
  Earlier:
  - users have `email_verified_at`, a time or none.
  ```
- A rename is a migration:

  ```
  Earlier:
  - sessions name `shared` as `public`.
  ```

## Cases

- The cases follow the rules of `operations.md`: numbered, read in
  order, `Otherwise:` only as the last one; one case unnumbered. No
  `Result:`, and no `unspecified` case.
- A guard reads the stored data as a whole, so that one case applies to
  all of it. What differs from one thing to another is in the effect,
  e.g. "each tool with a borrower is due in 14 days; each other tool has
  no due date".
- A case without `Effect:`, or stored data outside all the guards, changes
  nothing: such data already is of the model.
- The effects read the stored data before the migration. A step that
  reads what another leaves is a migration of its own, `After:` it.
- A case reads `now`, the time the migration runs, when it needs it.
- A migration has no inputs and no result. It runs once on each
  stored data, before any operation; `technical.md` says how, e.g.
  Alembic migrations at start.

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

Earlier:
- sessions have no `shared` nor `created_at`.

Cases:
- [existing] Effect: each session is not shared, and created `now`.
```

## Frozen

- A released migration is never edited: a mistake in it is fixed by
  a new migration.
- Its model is the one of the change that adds it, in the history; a
  later change of the model leaves it as written.
- It calls no definition and runs no operation: it writes out the rule
  in full. These can change in a later increment, and the meaning of a
  released migration would change with them. A function of a language is
  also in prose: "the name in lower case", not `lower(name)`.

## Coverage

- One test per case, citing its path, e.g.
  `/core/migrations/name-lines/lines`: it writes stored data of the
  earlier form directly, runs the migration, and checks the state
  after it.
- The tests of a released migration are frozen with it.

## Grammar

The notation is the one of [README.md](README.md#grammar), as is `tag`;
`part`, `cases` and `effect` are those of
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
- `after` is left out only in the first migration of a domain.

## Semantics

### Forms

- **Model:** the one a migration is written for, i.e. the model of the
  change that adds it.
- **Earlier form:** that model, changed by `Earlier:`. It has its own
  states and its own invariants.

### Transitions

- A migration is a set of transitions from the states of the earlier form
  to the states of the model. Its label is the migration and the case.
- The cases give them as those of an [operation](operations.md#semantics)
  do, with one difference: outside all the guards, the data stays as it
  is. No caller is there to be answered, and all stored data must reach
  the model.
- The effects follow the rules of an operation's: they read the data
  before, apply together, and leave what they do not name.
- `now` is one value for the whole migration.

### Order

- Stored data goes once through each migration it has not been through,
  in an order that `After:` allows, before any operation runs.
- Two migrations that `After:` leaves unordered give the same data in
  either order: neither reads or changes what the other changes.
- A new state, from `Initial state:`, is of the model: it needs no
  migration.

### Obligations

In the change that adds it:

- **Invariants:** from every state of the earlier form, the state after is
  valid in the model, whichever case applies, and when none does.
- **Well-definedness:** as for an
  [operation](operations.md#obligations), on the data before.
- **Feasibility:** when a case applies, some state after is possible.
- **Declaration:** every value it reads is declared in `model.md` or in
  `Earlier:`.

A change of the state, a type or an invariant within it, that a released
state may break has its migration.
