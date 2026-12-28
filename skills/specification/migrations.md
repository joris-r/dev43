# Writing migrations.md

## Logic

A migration brings data already stored to the model it is written for.
It speaks of a model that no longer exists, so it declares the
difference, then the change that removes it.

A change of the state, a type or an invariant that released data may
break needs one: the specification is open without it.

## Form

```
## <Change>

Part:
- /common/technical/<part>

After:
- <path of a migration>

Earlier:
- <How the stored data differs from the model, e.g. users have
  `email_verified_at`, a time or none.>

Cases:
1. [<tag>] When <condition on the stored data>:
   - Effect: <change of the stored data>.
2. [<tag>] Otherwise:
   - Effect: <change of the stored data>.
```

## Constraints

- It is next to the `model.md` whose stored data it changes, and changes
  only the data of that domain.
- `Part:` is there when the domain has states on several parts. Each instance
  runs the migration for itself, when it is updated: until then, the others
  may still hold and send the earlier form.
- `Earlier:` is always there, and declares, with its type, every value
  the cases read that the model no longer has. What it does not name is
  as in the model.
- The cases follow the form of `operations.md`, with no input and no
  result. They may read `now`.
- A guard reads the stored data as a whole: one case applies to all of it.
  What differs from one thing to another is in the effect, "each tool with
  a borrower ...; each other tool ...". Data outside all the guards stays
  as it is, and must already be of the model.
- The effects read the data before the migration. A step that reads what
  another leaves is a migration of its own, `After:` it.
- `After:` cites migrations of the domain or of one it depends on,
  with no cycle. In a domain, only the first migration cites none of
  its own domain: a new one cites those whose result it reads, or else
  the last one. The order of the sections means nothing. Two migrations
  left unordered change and read different data.
- The result meets every invariant of the model, whatever the earlier
  data.
- A released migration is never edited, nor are its tests, even when the
  model changes: a mistake is fixed by a new migration.
- It calls no definition and runs no operation: write out their rule in
  full. They can change later, and the meaning of a released migration
  would drift with them. No `name(...)` in backticks, even of a language:
  "the name in lower case".
- No case is `unspecified`.
- `technical.md` says how migrations run.

## Advice

- Prefer a change of the model that the stored data already meets, e.g. a
  new field that is `optional`: it needs no migration.
