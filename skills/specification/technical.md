# Writing technical.md

## Logic

How the software is built and tested: the choices that are costly to
change or that the human cares about, and that review checks, since no
test does. The tests phase reads its test policy here.

If a test can observe it through an interface, it belongs to that
interface: a refused request in `api.md`, a response time in
`performance.md`. Here stays the tool behind it, e.g. the mail server.

A part is something that runs on its own, and that the others reach only
through an interface: a server, a single-page application, a worker. A
module or a library is no part. Two parts may share code and storage,
e.g. a server and a command line on the same database.
Between two parts, a call may get no answer and an attacker may stand:
this is why the parts are named.

## Form

That of `common`, for the whole software:

```
Stack:
- <Language, framework, storage, main dependency.>
- <Where it runs, and its configuration.>
- [!<tag>] <A fact of the environment another document cites, and who
  provides it.>

Architecture:
- <How the parts talk to each other.>
- <The repository layout.>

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

<What the part is for.>

Stack:
- <Language, framework, storage, main dependency.>

Conventions:
- <A code rule of this part.>
```

That of another domain, or of the top level, only when needed:

```
Runs on:
- /common/technical/<part>
- <operation>: /common/technical/<other part>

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
- With several parts, `Architecture:`, and one section per part, with its
  description. With one part, no section: its content goes in `Stack:` and
  `Conventions:`.
- A statement has a tag only when another document cites it; the tag
  starts with `!`:
  - a rule of the code, under `Conventions:`, which reading the repository
    answers by yes or no;
  - a fact of the environment, under `Stack:`, which names who provides it,
    e.g. `The carrier's gateway limits requests per address.` Ask the human
    to confirm it, now and each time the hosting changes.

  What a test can observe at a reasonable cost is neither: it goes in the
  document of its interface.
- With several parts, each domain says in its own `technical.md`, and the
  top level in its own, under `Runs on:`, where its operations run: a
  part, one item each if several, for all of them;
  `<operation>: <part>, <part>` for one, in place of those. `common` says it
  before its `Conventions:` when it has operations. A refinement, or an
  operation run by an effect, runs on the same parts as the operation it is
  with. With one part, nothing says it.
- An interface runs an operation on its own part when that part runs it,
  else on another; when several others do, `Architecture:` says which.
- Every statement of the specification without `!` can be observed at
  some level: a new kind, e.g. the first email, adds to a level in the same
  change. The levels go from the cheapest to the most expensive. With a
  `performance.md`, a level observes the response times, on data seeded to
  its sizes.
- Each suite has a budget from its first test, raised only by the human.
- That of `common` cites no other domain: a convention that does goes to the
  `technical.md` of that domain, or of the top level when it cites several.

## Advice

- Put the dependency audit in `Full` when the software is exposed.
