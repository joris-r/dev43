# performance.md

How large the data grows, and how fast the software answers at that
size. The human states both: the agent cannot guess them. Tests then
check the times against data of that size, so a slow read, e.g. one
without an index, fails a test.

The [grammar](#grammar) gives the form, the [semantics](#semantics) what a
size and a limit promise.

## Skeleton

```
# <software>: performance

Sizes:
- <Path of a section of model.md>: <how many, at a horizon>.
- <Path of a section of model.md>: <how many> per <owner>, <how many> in
  the largest.
- <An input that can be large>: <how large>.

Measured:
- <Where, from what to what>, on <machine>, at the sizes above.

Response times:
- [<tag>] <Pages, runs or calls>: at most <duration>.
```

## Sections

- `performance.md` has only its anonymous section: `Sizes:`,
  `Measured:`, then `Response times:`.
- `Sizes:`: one item per section of `model.md` whose values the
  state holds with no maximum number, e.g. an entity: its path, then
  how many, in all or per owner, at a horizon, e.g. `after 5 years`.
  Then one item per input that can be large, e.g. an uploaded file.
  Its items carry no tag.
- `Measured:`: its one item says how a time is measured and on which
  machine, untagged.
- `Response times:`: one tagged item per limit: what it holds for,
  by path or as a group, then the duration. Its path is
  `/performance/general/<tag>`.
- An item for a group names what it leaves out, e.g. `Every other
  page, run and call`.

A web application where associations plan the shifts of their
members:

```
# Shifts: performance

Sizes:
- /core/model/association: 500, after 5 years.
- /core/model/membership: 50 per association, 400 in the largest.
- /planning/model/slot: 20 per association, 100 in the largest.
- /planning/model/registration: 2 per member per week, kept 5 years.
- /planning/model/absence: 10 per member per year, kept 5 years.

Measured:
- On the server, from the request received to the end of its
  answer, on 4 cores, at the sizes above.

Response times:
- [export] /api/export-registrations: at most 5 s.
- [pages] Every other page, run and call: at most 300 ms.
```

## Grammar

The notation is the one of [README.md](README.md#grammar), as is `tag`;
`section-path` is the one of [model.md](model.md#grammar).

```
document    ::= sizes measured times

sizes       ::= "Sizes:"          { "- " size "." }
size        ::= section-path ": " <how many> [ ", " <horizon> ]
              | section-path ": " <how many> " per " <owner>
                [ ", " <how many> " in the largest" ] [ ", " <horizon> ]
              | <input> ": " <how large>
measured    ::= "Measured:"       "- " <from what to what, on which
                                  machine> "."
times       ::= "Response times:" limit { limit }
limit       ::= "- [" tag "] " ( timed { ", " timed } | <a group> )
                ": at most " <duration> "."
timed       ::= <path of a page, of an event that runs an operation, or of
                a call>
```

## Semantics

### A size

- It is what the software holds without slowing down, not a limit: nothing
  refuses the value after it. A refusal is a case of `operations.md`.
- All the sizes hold at once, in a state that meets the invariants: it is
  the state every time is measured in.
- `50 per association` is 50 in each. `400 in the largest` adds that at
  least one has 400. The largest of several sizes is the same owner: the
  largest association has both 400 members and 100 slots.

### What is timed

- **A call** of `api.md`: from its arrival to the end of its answer.
- **A run** of `ui.md`: as the call it goes through, when `api.md`
  describes it, under the limit of that call; otherwise on its own, from
  the request to the end of its answer.
- **A page:** what the server sends when it opens, without the runs it
  starts.

So each request is timed once. `Measured:` may take the side of the person
instead, `in the browser, from the click to the display`: then a page is
timed until its runs on arrival are shown, a run until its outcome is, and
a call only when something else than the pages makes it.

Waiting for the outside is not counted: the answer to a fetch comes at
once, and a send is not part of the answer. A part of the software is not
the outside: its time counts.

### A limit

- It holds for every request the software accepts, so for the heaviest: the
  largest owner, the widest range, the largest input of `Sizes:`. A
  request that deserves more time has a limit of its own.
- It is on the usual time: the median of the same request repeated, alone,
  on the machine of `Measured:`, doing nothing else. `Measured:` may say
  stricter, e.g. `95 requests out of 100`.

### Obligations

- **Sizes:** each section of `model.md` whose values the state holds with
  no maximum number has a size, and each input that can be large.
- **Limits:** each page, run and call is under exactly one limit, a run
  under the one of its call when it has one.

### What is not promised

- The occasional slow request: half of them may be slower than the median.
- The load of concurrent requests: they come one at a time.
- What a person waits when a third party is slow: the delay in `Failure:`
  of `outbound.md` bounds it.

## Where it lives

- Optional. When present, one `performance.md`, at the top level
  only.

## What it holds

- By the silver rule, only the sizes and the limits the human cares
  about.
- Sizes and times, never how they are met, e.g. an index: that is
  left to the agent, and the tests check it.

## Coverage

- `technical.md` has a level that observes the response times, on
  data seeded to the sizes, e.g. `Performance: pytest against
  PostgreSQL seeded to the sizes of performance.md`. The seed may write
  the data directly, without the operations, in a state that meets the
  invariants.
- A limit is covered on each page, run and call it holds for: one
  test each, on its heaviest request, citing its path, e.g.
  `/performance/general/pages`.
- The sizes are not cited: the seed follows them. The level checks,
  before timing, that the seeded data reaches each size.
