# api.md

The calls into the software: by another software, a person at a
command line, or the system itself at a time or on an event. It
follows the rules of [the interfaces](README.md#interfaces).

A web application's server is reachable by anyone, not only by its
pages: its routes are calls of `api.md`, also those only its pages
make.

## Skeleton

```
Inputs:
- `<input>`: <what every call gives it, e.g. the visitor of this
  browser>.

Statements:
- [<tag>] <What holds for every answer, e.g. its format.>
- [<tag>] <A call that reaches no operation, e.g. an input not of its
  type, and its answer.>
- [<tag>] <A static file something outside relies on, e.g.
  `/robots.txt`.>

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
- [<tag>] <When or on what event.>

Runs:
- <operation>

Answers:
- [<case>] <What the system gets back, e.g. an exit code.>
```

## Sections

- The anonymous section, when needed, holds `Inputs:`, `Statements:`
  and `Answers:`, in this order. Then one section per call, with a
  name of its own. A call that is the only one running its operation
  takes the operation's name.
- Two calls running the same operation, e.g. by HTTP and by a
  command line, are two sections, each tested on its own.
- A call's clauses are in this order: `Call:` or `Trigger:`, `Runs:`,
  `With:` and `Invalid:` when needed, `Answers:`.
- `Call:` is its binding: what the caller sends.
- A call by the system has `Trigger:` in place of `Call:`, its one
  item tagged. A trigger may be an answer of `outbound.md`, by its
  path: `- [paid] On /outbound/payment/accepted.`. Its answers give
  what the system gets back, e.g. an exit code the scheduler reads to
  retry.

## Answers

- An item of `Answers:` gives the answer to its case: a status and a body, or an
  output and an exit code.
- It cites the values of the result by their names, e.g.
  `` 201 with `{"login": "<login>"}` ``.
- A call that reaches no operation is answered under `Statements:`
  of the anonymous section, also a call whose fetch fails.
- The values that no guard of the operation accepts are answered under
  `Invalid:` of the call, one item per condition, as
  [the interfaces](README.md#interfaces) say, under a tag that is no case:
  `` - [by-zero] When `b` is 0: 422, error `by-zero`. `` They are read in
  order, once the types are checked; the first that holds gives the
  answer, and the operation does not run.

## Running an operation

- An input takes, by its name, a value of the route, of the body, of
  the arguments or of the answer of `outbound.md` that triggers the
  call, or else what `Inputs:` of the anonymous section gives. Any
  other input is listed under `With:`, one per item, `` `<input>`:
  <source>``, e.g.
  `` `rate`: from /outbound/exchange-rate with `currency` ``.

An anonymous section, a call and a call by the system:

```
Inputs:
- `visitor`: the visitor of the browser, by its session cookie.
- `now`: the server's clock when the call arrives.

Statements:
- The pages call the server; JSON in answer.
- [malformed] A call with an input missing or not of its type: 422;
  no operation runs.
- [unfetched] A call whose fetch fails: 503, error `unavailable`; no
  operation runs.
- [error] An answer naming an error reads `{"error": "<error>"}`.

Answers:
- [unauthenticated] 401, error `signed-out`.

## Rename

Call:
- `PATCH /api/items/<id>` with `{"title": "Groceries"}`

Runs:
- /boards/operations/rename

Answers:
- [unknown] 404, error `unknown`.
- [owner] 403, error `not-yours`.
- [renamed] 200 with `item`: `{"id": "<id>", "title": "<title>"}`.

## Clean up sessions

Trigger:
- [nightly] Every day at 03:00.

Runs:
- /accounts/operations/clean-up

Answers:
- [cleaned] Exit code 0.
```

## Where the API lives

- The project chooses: one `api.md` per domain when its domains have
  calls of their own, or one top-level `api.md`.
- `_api/README.md`, the map of a large API, lists the calls under
  `Sections:`.
