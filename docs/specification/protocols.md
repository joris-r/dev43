# protocols.md

A place to study an algorithm: how several actions reach a goal together,
when they may overlap or fail, between [parts](technical.md#parts) or between
two requests on one.

It is optional. The project writes a protocol when it finds a problem worth
studying; finding and solving it is the project's work.

The [grammar](#grammar) gives the form, the [semantics](#semantics) what a
protocol binds.

## Skeleton

```
## <Protocol>

<What it is for.>

Goal:
- <What is to hold, or to happen.>

How:
- <The steps, or the technique, citing the operations, events and calls.>

Breaks:
- <What may go wrong>: <what follows>.
- [<tag>] <The same, for one that a test checks.>
- <What may go wrong>. Accepted: <what happens, and why it is fine>.
```

## Sections

- One section per protocol, named after what it reaches. The anonymous
  section is empty.
- `Goal:` says what is to hold, e.g. an invariant of `model.md` under
  requests at the same moment, or what relates two parts, which no
  invariant can say; or what is to happen in the end.
- `How:` says how it is reached. It cites what a person or a caller can see,
  which is in the operations and the interfaces: a protocol adds none. How
  the code reaches the goal, e.g. a wait or a lock, is in the protocol
  itself.
- `Breaks:` holds what the project chose to study. One may be accepted, with
  what happens then.
- A break has a tag when the project wants it tested. Without a tag, it is
  only studied.

## What may go wrong

Advice, to think with, not a list to go through:

- the state changed since the sender read it;
- a request is lost, or its answer: the sender cannot tell which;
- a request is sent twice, by a person or a library;
- two requests arrive, or are answered, in another order;
- a copy of a request arrives long after the others;
- a part stops halfway, e.g. a tab closed, a server restarted;
- two parts run different versions, e.g. a tab opened before an update;
- two runs read the same state before either writes.

On one part, from the planning of an association:

```
## Keep names distinct

Goal:
- /core/model/membership/distinct-names holds when several requests give
  names at the same time.

How:
- /core/operations/add-member and /core/operations/set-local-name each wait
  for the others on the same association, before they read.

Breaks:
- [both-read] Two requests read the members before either writes: the wait
  prevents it.
```

Between two parts, a page and its server:

```
## Book a slot

Goal:
- The server holds a new booking of the slot, and the tab shows it.

How:
- /ui/dialog-booking/book-click calls /api-http/book; then the dialog
  closes, and /ui/page-day/show loads the day again.

Breaks:
- [lost-answer] The slot is booked, and the tab cannot know it:
  /ui/dialog-booking/book-click/lost asks for a new try, and the day loads
  again.
- [twice] The new try finds the booking of the first:
  /bookings/operations/book/held, and the dialog closes.
```

Between a send and the screen, when the send fails after the page was
answered: the failure is recorded in the state, and the page loads it. See
"Report a failed email" in
[03_room_booking](../examples/03_room_booking/docs/protocols.md).

## Grammar

The notation is the one of [README.md](README.md#grammar), as is `tag`. In
`_protocols/`, each section is a file, its title in place of the heading.

```
document    ::= { section }
section     ::= "## " <name> [ description ] goal how [ breaks ]
goal        ::= "Goal:"        { "- " <what holds, or happens> "." }
how         ::= "How:"         { "- " <a step, or a technique> "." }
breaks      ::= "Breaks:"      { "- " [ "[" tag "] " ] break }
break       ::= <what may go wrong> ": " <what follows> "."
              | <what may go wrong> ". Accepted: " <what happens, and why> "."
```

- The items of `How:` are numbered when their order matters.

## Semantics

- **The goal** is a statement like another: it always holds, or always
  happens in the end, for all runs, but for what an accepted break says. A
  [scenario](scenarios.md) tells one run, as an example.
- **How** binds the code where it says how the goal is reached: another
  technique is a change of the protocol.
- **A break** says that the goal is still reached when it happens, and by
  what.

### Obligations

- **Agreement:** the operations and the interfaces it cites do what it says
  of them.
- **Goal:** the steps reach it, whatever the order that the
  [channels](technical.md#channels) allow, and whatever break is listed.

## Coverage

- A tagged break is covered by one test, which makes it happen and checks
  what follows, citing its path, e.g. `/core/protocols/keep-names-distinct/both-read`.

## Where it lives

- In the domain that may cite all it needs, else at the top level.
- `security.md` may cite one as a mitigation, e.g. "a code works only
  once".
