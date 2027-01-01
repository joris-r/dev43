# Writing api.md

Follow also Interfaces, in [SKILL.md](SKILL.md).

## Logic

Each section is a way to call the software, or one of its parts: by another
software, another part, a person at a command line, or the system itself, at
a time or on an event. Anyone can call a server, not only its pages, so the routes its
pages use are here too, and each call must be safe alone.

## Form

```
Part:
- <path of the part>

Default inputs:
- `<input>`: <what every call gives it, e.g. the session of the
  token received>.

Format:
- [<tag>] <How a value is written in the calls and the answers.>

Invalid:
1. [<tag>] When <condition on the call, e.g. an input is missing or not
   of its type>: <answer>.

Default failure:
- [<tag>] <Answer to a call whose fetch fails.>

Default answers:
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

Failure:
- [<tag>] <Answer when its fetch fails, if not the default.>

Answers:
- [<case>] <Status and body, or output and exit code.>

## <Call only the parts of the software make>

Runs:
- <operation>

## <Call by the system>

Trigger:
- [<tag>] <When, or on what event, e.g. Every day at 03:00.>

Runs:
- <operation>

Answers:
- [<case>] <What the system gets back, e.g. an exit code.>

## <Static file something outside relies on>

Call:
- `<method> <route>`

Answers:
- [<tag>] <The file.>
```

## Constraints

- One section per call; two ways to run one operation are two sections.
  A call alone to run its operation takes its name.
- An input is taken by its name from the route, the body, the arguments or
  the triggering answer, or else from `Default inputs:`. Any other is under
  `With:`, which replaces the default, e.g.
  `` `rate`: from /outbound/exchange-rate with `currency` ``.
- A trigger may be an answer of `outbound.md`:
  `- [paid] On /outbound/payment/accepted.` With several triggers, any of
  them makes the call.
- With several parts, the `api.md` of a part lists every call it accepts,
  those of the other parts included. One that only the parts make may leave
  its route and its format free: it has neither `Call:` nor `Answers:`, and
  `Format:` says once, "A call without `Call:` is answered by the name of
  its case and its result; its route and its format are left free."
- What `Default inputs:` or `With:` gives, another part does not send.
- An answer cites the result by its names:
  `` 201 with `{"login": "<login>"}` ``. It reads the state after the
  operation.
- `Format:` holds all that links the text exchanged to the values, both
  ways: the format of a body, how a type is written, what an input goes
  through before its type is checked, a cookie, the form of an error.
- `Invalid:` answers the calls refused before any fetch or operation. Its
  items are read in order, numbered when there are several, and their
  tags are no cases.
  - In the anonymous section, on the call as received: its origin, its
    size, an input missing or not of its type. After them, every input
    has a value of its type.
  - Then in the call, for the values no guard accepts:
    `` - [by-zero] When `b` is 0: 422, error `by-zero`. ``
- A call without `Runs:` is a static file: `Call:` and one answer.
- An answer of `outbound.md` received twice makes two calls: when the
  second must do something else, the operation has a case for it, e.g.
  `already-paid`.

Place: one `api.md` per domain, or one at the top level, as the project
chooses; with several interfaces, one document each. HTTP and a command
line are two: `api-http.md` and `api-cli.md`. What holds for the calls of
every domain is in the anonymous section of the `api.md` of the root; with one
top-level `api.md`, in its own.

## Advice

- A trigger that must not be missed says what happens when the software is
  stopped at that time, e.g. "Every day at 03:00, or at the next start if
  missed." Ask the human when a missed one would do harm.
