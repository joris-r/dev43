# Writing api.md

Follow also Interfaces, in [SKILL.md](SKILL.md).

## Logic

Each section is a way to call the software: by another software, a
person at a command line, or the system itself, at a time or on an
event. Anyone can call a server, not only its pages, so the routes its
pages use are here too, and each call must be safe alone.

## Form

```
Inputs:
- `<input>`: <what every call gives it, e.g. the visitor of the
  browser, by its session cookie>.

Statements:
- [<tag>] <What holds for every answer.>
- [<tag>] <A call that reaches no operation, and its answer, e.g. an
  input missing or not of its type: 422.>

Answers:
- [<case>] <Answer to a case several operations share, for every call.>

## <Call>

Call:
- `<method> <route>` with `<body>`, or `<command> <arguments>`

Runs:
- <operation>

With:
- `<input>`: <source>

Invalid:
- [<tag>] When <condition on the inputs>: <status and body, or output
  and exit code>.

Answers:
- [<case>] <Status and body, or output and exit code.>

## <Call by the system>

Trigger:
- [<tag>] <When, or on what event, e.g. Every day at 03:00.>

Runs:
- <operation>

Answers:
- [<case>] <What the system gets back, e.g. an exit code.>
```

## Constraints

- One section per call; two ways to run one operation are two sections.
  A call alone to run its operation takes its name.
- An input is taken by its name from the route, the body, the arguments,
  the triggering answer, or `Inputs:` of the anonymous section. Any other
  is under `With:`, e.g.
  `` `rate`: from /outbound/exchange-rate with `currency` ``.
- A trigger may be an answer of `outbound.md`:
  `- [paid] On /outbound/payment/accepted.`
- An answer cites the result by its names:
  `` 201 with `{"login": "<login>"}` ``. It reads the state after the
  operation.
- What reaches no operation is answered under `Statements:` of the
  anonymous section: a malformed call, a failed fetch, a static file
  something outside relies on.
- `Invalid:` answers the values no guard accepts, in order, once the types
  are checked: `` - [by-zero] When `b` is 0: 422, error `by-zero`. `` Its
  tags are no cases.

Place: one `api.md` per domain, or one at the top level, as the project
chooses.
