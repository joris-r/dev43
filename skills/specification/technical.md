# Writing technical.md

## Logic

How the software is built and tested: the choices that are costly to
change or that the human cares about, and that review checks, since no
test does. The tests phase reads its test policy here.

If a test can observe it through an interface, it belongs to that
interface: a refused request in `api.md`, a response time in
`performance.md`. Here stays the tool behind it, e.g. the mail server.

## Form

It has only its anonymous section:

```
Stack:
- <Language, framework, storage, main dependency.>
- <Where it runs, and its configuration.>

Architecture:
- <A part, and how it talks to the others.>
- The operations run on the <part>.
- /accounts/operations/choose-language runs on the <other part>.

Conventions:
- <A code rule the human cares about.>
- [!<tag>] <A rule another document cites.>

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
```

## Constraints

- `Stack:`, `Test levels:`, `Test budget:` and `Checks:`, with its
  `Full` item, always, at the top level. `Architecture:` when there are
  several parts; with one part, its content goes in `Stack:`. The rest
  when the human cares.
- A statement has a tag only when another document cites it; the tag
  starts with `!`.
- Each operation is under exactly one item saying where it runs: the
  item naming it, else `The operations run …` of its domain, else of the
  top level. If the top level has that item, no domain repeats it. A run
  that reaches another part over a network has a `No answer:` outcome
  in `ui.md`.
- Every statement of the specification without `!` can be observed at
  some level. With a `performance.md`, a level observes the response
  times, on data seeded to its sizes.
- Each suite has a budget from its first test.
- The dependency audit is in `Full` when the software is exposed.
- A domain may have its own `technical.md`, for what holds there alone.
