# api.md

The calls into the software, or into one of its
[parts](technical.md#parts): by another software, another part, a person at a
command line, or the system itself at a time or on an event. It
follows the rules of [the interfaces](interfaces.md).

With several parts, the `api.md` of a part lists every call it accepts, so
that what can reach it is known.

A web application's server is reachable by anyone, not only by its
pages: its routes are calls of `api.md`, also those only its pages
make.

Each call gets one answer. The [grammar](#grammar) gives the form, the
[semantics](#semantics) the steps from the call to its answer.

## Skeleton

```
Part:
- <part>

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
- [<tag>] <Answer to this call when its fetch fails.>

Answers:
- [<case>] <Status and body, or output and exit code.>

## <Call that only the parts of the software make>

Runs:
- <operation>

## <Call by the system>

Trigger:
- [<tag>] <When or on what event.>

Runs:
- <operation>

Answers:
- [<case>] <What the system gets back, e.g. an exit code.>

## <Static file>

Call:
- `<method> <route>`

Answers:
- [<tag>] <The file.>
```

## Sections

- The anonymous section, when needed, holds `Part:`, `Default inputs:`,
  `Format:`, `Invalid:`, `Default failure:` and `Default answers:`, in this
  order.
  `Part:` is there when the software has
  [several parts](interfaces.md#parts-and-interfaces). Then one section per
  call, with a name of its own. A call that is the only one running its
  operation takes the operation's name.
- Two calls running the same operation are two sections, each tested on
  its own; by HTTP and by a command line, they are in two
  [interfaces](interfaces.md#parts-and-interfaces).
- A call's clauses are in this order: `Call:` or `Trigger:`, `Runs:`,
  `With:`, `Invalid:` and `Failure:` when needed, `Answers:`.
- `Call:` is its binding: what the caller sends.
- A call that only the parts of the software make may leave it free: it has
  neither `Call:` nor `Answers:`, only `Runs:`, and `With:`, `Invalid:` or
  `Failure:` when needed. `Format:` then says so once: "A call without
  `Call:` is answered by the name of its case and its result; its route and
  its format are left free."
- A call by the system has `Trigger:` in place of `Call:`, one
  tagged item per trigger: any of them makes the call. A trigger may be
  an answer of `outbound.md`, by its path:
  `- [paid] On /outbound/payment/accepted.`. Its answers give
  what the system gets back, e.g. an exit code the scheduler reads to
  retry.
- A static file something outside relies on, e.g. `/robots.txt`, is a
  call without `Runs:`. It has one answer, since nothing chooses between
  several.

## Format

`Format:` links the text exchanged to the values of the model, both
ways: how an input is read from a call, and how an answer is written.
It holds:

- the format of the bodies or of the output, and how a type is written,
  e.g. ``[instant] An instant reads `YYYY-MM-DDTHH:MM`, in Europe/Paris.``;
- what an input goes through before its type is checked, e.g. a
  definition `normal-email`;
- what every answer carries, e.g. a cookie holding the token of the
  session, or the form of an error.

## Running an operation

- An input takes, by its name, a value of the route, of the body, of
  the arguments or of the answer of `outbound.md` that triggers the
  call, or else what `Default inputs:` gives. Any
  other input is listed under `With:`, which replaces the default, one per
  item: what `Default inputs:` or `With:` gives, another part does not send.
  It reads `` `<input>`:
  <source>``, e.g.
  `` `rate`: from /outbound/exchange-rate with `currency` ``.

## Answers

- An answer is a status and a body, or an output and an exit code.
- `Invalid:` answers the calls that are refused before any fetch or
  operation, one item per condition. The items are numbered when there
  are several, since they are read in order.
  - In the anonymous section, a condition is on the call as it is
    received: its origin, its size, an input missing or not of its
    type. It applies to every call, or to those it names, e.g. "When a
    command has ...".
  - In a call, it is on the values of the inputs, for those that no
    guard of the operation accepts, as
    [the interfaces](interfaces.md) say:
    `` - [by-zero] When `b` is 0: 422, error `by-zero`. ``
  - Its tag is no case. A page that calls it may
    [answer this tag](ui.md#calling-or-running-an-operation), as that of
    `Failure:`.
- `Failure:` answers, by one item, a call whose fetch fails. `Default
  failure:` answers the calls that have no `Failure:` of their own. A page
  that calls it may [answer this tag](ui.md#calling-or-running-an-operation).
- `Answers:` answers each case of the operation, under the case's tag. An
  answer cites the values of the result by their names, e.g.
  `` 201 with `{"login": "<login>"}` ``.
- An answer of `Default answers:` is for every call whose operation
  has the case. A call needing another gives its own line, which replaces
  it.

An anonymous section, a call, a call by the system and a static file:

```
Default inputs:
- `session`: the one whose token is in the cookie `session`; none otherwise.
- `now`: the server's clock when the call arrives.

Format:
- JSON in the bodies.
- [error] An answer naming an error reads `{"error": "<error>"}`.

Invalid:
1. [origin] When the `Origin` is not the one of the pages: 403, error
   `forbidden`.
2. [malformed] When an input is missing or not of its type: 422, error
   `malformed`.

Default failure:
- [unfetched] 503, error `unavailable`.

Default answers:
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

## Robots

Call:
- `GET /robots.txt`

Answers:
- [robots] 200, plain text: every robot is refused everywhere.
```

## Grammar

The notation is the one of [README.md](README.md#grammar), as is `tag`;
`operation-path` is the one of [operations.md](operations.md#grammar). In
`_api/`, each section is a file, its title in place of the heading.

```
document    ::= [ anonymous ] { section }
anonymous   ::= [ part ] [ default-inputs ] [ format ] [ invalid ]
                [ default-failure ] [ default-answers ]
section     ::= call | part-call | system-call | static
call        ::= "## " <name>
                binding runs [ with ] [ invalid ] [ failure ] [ answers ]
part-call   ::= "## " <name>
                runs [ with ] [ invalid ] [ failure ]
system-call ::= "## " <name>
                trigger runs [ with ] [ invalid ] [ failure ] [ answers ]
static      ::= "## " <name>
                binding "Answers:" "- [" tag "] " <answer>

part        ::= "Part:"        "- /common/technical/" <part>
default-inputs
            ::= "Default inputs:"
                               { "- `" <input> "`: " <source> }
format      ::= "Format:"      { "- " [ "[" tag "] " ] <format> }
binding     ::= "Call:"        "- " <what is sent> { "- " <what is sent> }
trigger     ::= "Trigger:"     { "- [" tag "] " occurrence }
occurrence  ::= <time or event> | "On " outbound-path "/" tag "."
runs        ::= "Runs:"        "- " operation-path
with        ::= "With:"        { "- `" <input> "`: " source }
source      ::= <source> | fetch
fetch       ::= "from " outbound-path
                [ " with `" <value> "`" { ", `" <value> "`" } ]

invalid     ::= "Invalid:"     ( "- " refusal
                               | number ". " refusal { number ". " refusal } )
refusal     ::= "[" tag "] When " <condition> ": " <answer>
failure     ::= "Failure:"     "- [" tag "] " <answer>
answers     ::= "Answers:"     { "- " tags " " ( <answer> | "Unspecified." ) }
default-failure
            ::= "Default failure:"
                               "- [" tag "] " <answer>
default-answers
            ::= "Default answers:"
                               { "- " tags " " <answer> }
tags        ::= "[" tag "]" { ", [" tag "]" }

outbound-path
            ::= [ "/" <domain> ] "/outbound" [ "-" <interface> ]
                "/" <section>
```

- `answers` is left out of a `call` only when the defaults answer all the
  cases of its operation.

## Semantics

### Steps

A call goes through these steps. The first that gives an answer ends it.

1. **Arrival:** each input that no fetch gives takes its value, read as
   `Format:` says. `now` is the time of the arrival.
2. **Checks:** the conditions of `Invalid:`, those of the anonymous
   section, then those of the call, each in order. The first that holds
   gives the answer.
3. **Fetches:** each fetch under `With:` gives its input a value. When
   one fails, `Failure:`, or else the default, gives the answer.
4. **Run:** the operation makes one
   [transition](operations.md#transitions), at once: no other call sees
   the state in the middle of it.
5. **Answer:** the line of the case, in the call or else in
   `Default answers:`, gives the answer, written as `Format:` says. It
   reads the inputs, the result and the state after this transition,
   before any other. A call without `Call:` nor `Trigger:` answers the name of
   the case and the result, or the tag of its `Invalid:` or its `Failure:`.

A call that ends before step 4 leaves the state as it was. A call without
`Runs:` goes from step 2 to step 5.

### Calls by the system

- While the software runs, each occurrence of a trigger makes one call.
- An answer of `outbound.md` occurs each time it is received. Received
  twice, it makes two calls, each with its own steps: what the second one
  must do is a case of the operation, e.g. `already-paid`.
- What becomes of an occurrence while the software is stopped is left
  open, unless the trigger says it: "Every day at 03:00, or at the next
  start if missed."

### Obligations

- **Inputs:** once the conditions of the anonymous section are checked,
  each input that no fetch gives has a value of its type.
- **Coverage:** once those of the call are checked too, a case of the
  operation applies, whatever the state and the values fetched. A
  condition of the call holds for no call that a guard accepts.
- **Well-definedness:** each part of a condition or an answer has a value
  where it is read, as for a
  [definition](README.md#obligations-of-a-definition). E.g. an
  answer reads no field of an entity its operation deleted.

### What follows

- Calls overlap, but their transitions happen one at a time, in any
  order. The state may change between the arrival of a call and its
  transition: `now` and the values fetched may then be a little old.
- A caller that gets no answer cannot tell whether the transition
  happened. Calling again is a second call.

## Where the API lives

- The project chooses: one `api.md` per domain when its domains have
  calls of their own, or one top-level `api.md`. With several
  [interfaces](interfaces.md#parts-and-interfaces), each has its document,
  e.g. `api-worker.md`.
- What holds for the calls of every domain is in the anonymous section of
  `common/api.md`, as [What common gives](interfaces.md#what-common-gives) says;
  with one top-level `api.md`, in its own.
- `_api/README.md`, the map of a large API, lists the calls under
  `Sections:`.
