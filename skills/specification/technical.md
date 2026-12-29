# Writing technical.md

## Logic

How the software is built and tested: the choices that are costly to
change or that the human cares about, and that review checks, since no
test does. The tests phase reads its test policy here.

If a test can observe it through an interface, it belongs to that
interface: a refused request in `api.md`, a response time in
`performance.md`. Here stays the tool behind it, e.g. the mail server.

A part is a named place that carries data, or many places of one kind, its
instances: a server, one; a browser, one per browser; a tab, one per page
open. Parts work together only by messages, act on their own, have no common
clock, and each may fail alone. Two pieces of data that cannot be read or
changed together, at once, are in two parts. Programs that work on the same
data are one part, e.g. a server and a command line on one database. The
parts are named so that this distance is not hidden: a message may be lost,
or an attacker may stand between them.

## Form

That of `common`, for the whole software:

```
Stack:
- <Language, framework, storage, main dependency.>
- <Where it runs, and its configuration.>
- [!<tag>] <A fact of the environment another document cites, and who
  provides it.>

Architecture:
- <How the software is laid out, e.g. what serves the pages.>
- <The repository layout.>

Channels:
- [!<tag>] <Part> to <part>, <over what>: <what may happen to a message>.

Conventions:
- <A code rule the human cares about.>
- [!<tag>] <A rule of the code another document cites.>

Test levels:
- <Level>: <tool>; it observes <what>, and cannot observe <what>.

Test budget:
- <Suite>: at most <duration> on <machine>.

Test rules:
- <A test rule the human cares about.>

Checks:
- Full: `<command>`, running <tests, lint, types, dependency audit>.
- Impacted: `<command>`, running the tests it is given.
- Release: `<command>`, running <what runs only before a release>.

## <Part>

<What data the part carries.>

Instances:
- <one, or one per what>

Stack:
- <Language, framework, storage, main dependency.>

Conventions:
- <A code rule of this part.>
```

That of another domain, or of the top level, only when needed:

```
Conventions:
- <A code rule that holds here alone.>
```

## Constraints

- What is written binds the code everywhere. What is not is free when easy
  to undo, e.g. a routine library; costly to undo, e.g. a new service, a new
  storage, an outside service that receives data, it is added here once the
  human approves it.
- `Stack:`, `Test levels:`, `Test budget:` and `Checks:`, with its
  `Full` item, always, in `common`; `Stack:` may be in every part
  instead. The rest when the human cares.
- With several parts, `Architecture:`, `Channels:`, and one section per part,
  with its description and `Instances:`, one item. With one part, no section
  and no `Part:` in any document, unless its instances exchange messages: its
  content goes in `Stack:` and `Conventions:`.
- `Channels:` has one tagged item per channel between two parts, or two
  instances of one: over what the messages go, and whether one may be lost,
  late, received twice, or overtaken by another, by what a library does by
  default too. What the project does about it is a behavior, in the
  interface. Without a channel, two parts cannot tell each other anything.
  A channel may give a value as an instance starts, before it does or shows
  anything, e.g. a page reading the storage of its browser as it loads: it
  says so, and `Initial state:` may use the value.
  It also says when an answer comes in the same message as another: with the
  page, when the server renders it, for the calls of its `arrival`; or with
  the answer it follows, e.g. a change that brings the refreshed list. The
  calls stay separate in the specification.
- A statement has a tag only when another document cites it; the tag
  starts with `!`:
  - a rule of the code, under `Conventions:`, which reading the repository
    answers by yes or no;
  - a fact of the environment, under `Stack:`, which names who provides it,
    e.g. `The carrier's gateway limits requests per address.` Ask the human
    to confirm it, now and each time the hosting changes.

  A channel is a fact too, and names no provider.

  What a test can observe at a reasonable cost is neither: it goes in the
  document of its interface.
- Every statement of the specification without `!` can be observed at
  some level: a new kind, e.g. the first email, adds to a level in the same
  change. The levels go from the cheapest to the most expensive. With a
  `performance.md`, a level observes the response times, on data seeded to
  its sizes.
- Each suite has a budget from its first test, raised only by the human.
- That of `common` cites no other domain: a convention that does goes to the
  `technical.md` of that domain, or of the top level when it cites several.

## Advice

- What a channel may do, for some of them; any may be late, without limit:
  - HTTP, one request and its answer: lost when the connection breaks, twice
    if the client sends again, two requests in another order;
  - a WebSocket: lost when the connection breaks;
  - a queue, delivery at least once: twice, often in another order;
  - email: lost, sometimes without notice, and in another order.
- Put the dependency audit in `Full` when the software is exposed.
