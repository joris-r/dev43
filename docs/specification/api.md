# api.md

The calls into the software: by another software, a person at a
command line, or the system itself at a time or on an event. It
follows the rules of [the interfaces](README.md#interfaces).

A web application's server is reachable by anyone, not only by its
pages: its routes are calls of `api.md`, also those only its pages
make.

## Skeleton

```
## General

- `<input>`: <what every call gives it, e.g. the visitor of this
  browser>.
- [<tag>] <What holds for every answer, e.g. its format.>
- [<tag>] <A call that reaches no operation, e.g. an input not of its
  type, and its answer.>
- [<case>] <Answer to an inherited case, for every call.>
- [<tag>] <A static file something outside relies on, e.g.
  `/robots.txt`.>

## <Call>

`<method> <route>` with `<body>`, or `<command> <arguments>`, runs
<operation>.

- [<case>] <Status and body, or output and exit code.>

## <Call by the system>

[<tag>] <When or on what event>. Runs <operation>.

- [<case>] <What the system gets back, e.g. an exit code.>
```

## Sections

- `## General` comes first, then one section per call, with a name of
  its own. A call that is the only one running its operation takes
  the operation's name.
- Two calls running the same operation, e.g. by HTTP and by a
  command line, are two sections, each tested on its own.
- A call starts with its binding: what the caller sends, then
  `runs <operation>.`. Its lines follow, a bulleted list.
- A call by the system starts with its trigger, tagged, then
  `Runs <operation>.`. A trigger may be an answer of `outbound.md`,
  by its path: `On /outbound/payment/accepted.`. Its lines give what
  the system gets back, e.g. an exit code the scheduler reads to
  retry.

## Answers

- A line gives the answer to its case: a status and a body, or an
  output and an exit code.
- It cites the values of the result by their names, e.g.
  `` 201 with `{"login": "<login>"}` ``.
- `api.md` has no reserved tags: a call that reaches no operation is
  answered under `## General`, also a call whose fetch fails.

## Running an operation

- An input takes, by its name, a value of the route, of the body, of
  the arguments or of the answer of `outbound.md` that triggers the
  call, or else what `## General` gives. Any other input is listed
  after `runs <operation> with:`, one per line, `` `<input>`:
  <source>``, e.g.
  `` `rate`: from /outbound/exchange-rate with `currency` ``.

A general section, a call and a call by the system:

```
## General

The pages call the server; JSON in answer.

- `visitor`: the visitor of the browser, by its session cookie.
- `now`: the server's clock when the call arrives.
- [malformed] A call with an input missing or not of its type: 422;
  no operation runs.
- [unfetched] A call whose fetch fails: 503, error `unavailable`; no
  operation runs.
- [error] An answer naming an error reads `{"error": "<error>"}`.
- [unauthenticated] 401, error `signed-out`.

## Rename

`PATCH /api/items/<id>` with `{"title": "Groceries"}` runs
/boards/operations/rename.

- [unknown] 404, error `unknown`.
- [owner] 403, error `not-yours`.
- [renamed] 200 with `item`: `{"id": "<id>", "title": "<title>"}`.

## Clean up sessions

[nightly] Every day at 03:00. Runs /accounts/operations/clean-up.

- [cleaned] Exit code 0.
```

## Where the API lives

- The project chooses: one `api.md` per domain when its domains have
  calls of their own, or one top-level `api.md`.
- `_api/README.md`, the map of a large API, lists the calls.
