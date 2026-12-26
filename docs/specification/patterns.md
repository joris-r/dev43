# Patterns

Common shapes of `model.md` and `operations.md`.

## Checked input

A value typed by a person: a subset, its invariants, and a definition
`normal-<type>`, from a given value to the type. What receives the
given value, an interface or an operation, applies it before checking
the type.

```
## Title

Meaning:
- What the booking is for.

Subset of:
- `string`

Invariants:
- [form] 1 to 80 characters, trimmed, with no line break.

Definitions:
- [normal-title] `normal-title(text: string): string`: `text` trimmed.
```

## Secret

A value the software checks but never keeps: its type, the field
holding its hash, the definition that verifies it. A hash is salted:
the operation that sets it takes any `<hash>` such that
`matches(password, <hash>)`.

```
## User

Entity:
- `password_hash: string`, the Argon2id hash of their password.

## Password

Meaning:
- A secret a user chooses. Not stored: a user holds its hash.

Subset of:
- `string`

Invariants:
- [length] 8 to 128 characters.

Definitions:
- [matches] `matches(password: string, hash: string): boolean`: `hash`
  is an Argon2id hash of `password`.
```

## Clock

An operation reading the time: the input `now`, given by the
interface from the clock, by a test at any time. A deadline is a
guard on `now`; a type of `model.md`, e.g. an instant, only where the
project needs a precise one.

## Caller

State kept per caller: the operations that read or change it take the
caller as an input, e.g. `visitor: /accounts/model/visitor`, given by
the interface. An access rule is a guard on it, a case with its own
tag; an operation without one is open to anyone. A rule several
operations share is a definition, which each guard calls:

```
## Visitor

Entity:
- `session: optional /accounts/model/session`

Definitions:
- [signed-in] `signed-in(visitor: /accounts/model/visitor, t: /time/model/instant): boolean`:
  `visitor` has a `session`, and not `expired(visitor.session, t)`.
```

```
1. [unauthenticated] When not `signed-in(visitor, now)`.
```

## Expiry

A thing valid for a time: when it was made, a definition of when it
has expired, and an operation deleting what has.

```
## Session

Entity:
- `token: string`
- `user: /accounts/model/user`
- `created_at: /time/model/instant`

Definitions:
- [expired] `expired(session: /accounts/model/session, t: /time/model/instant): boolean`:
  `t` is 7 days or more after `session.created_at`.
```

The guards read it at `now`: "not `expired(visitor.session, now)`";
Clean up deletes "every session `<session>` such that
`expired(<session>, now)`", and "the `session` of every visitor that
keeps one of them becomes `none`".

## View for others

What an operation shows of an entity to someone not allowed to see
all of it: a type outside the state, with only what they may see.

```
## Busy slot

Meaning:
- A slot of a room booked by another user, without who or why.

Fields:
- `room: /bookings/model/room`
- `start: /time/model/instant`
- `end: /time/model/instant`
```

## Lifecycle

A thing that goes through states: a sum for its status, and invariants
by status.

```
## Invoice

Entity:
- `status: one of draft, sent, cancelled`
- `number: optional /billing/model/invoice-number`
- `sent_at: optional /time/model/instant`

Invariants:
- [number] A `sent` or `cancelled` invoice has a `number` and a
  `sent_at`; a `draft` has neither.
```

The operations move it from one status to the next: Send, from
`draft` to `sent`; Cancel, from `sent` to `cancelled`.
