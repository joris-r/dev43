# performance.md

How large the data grows, how many requests come together, and how fast the
software answers then. The human states them: the agent cannot guess them. Tests then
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

Load:
- <A page or a call>: <how many at once, or how many senders, how often>.

Measured:
- <Where, from what to what>, on <machine>, at the sizes above.

Response times:
- [<tag>] <Pages or calls>: at most <duration>.
```

## Sections

- `performance.md` has only its anonymous section: `Sizes:`, `Load:` when
  needed, `Measured:`, then `Response times:`.
- `Sizes:`: one item per section of `model.md` whose values the
  state holds with no maximum number, e.g. an entity: its path, then
  how many, in all or per owner, at a horizon, e.g. `after 5 years`.
  Then one item per input that can be large, e.g. an uploaded file.
  Its items carry no tag.
- `Load:`, optional: one item per page or call that arrives while others
  run: its path, then how many, e.g. `50 tabs, each every minute`, or `5 at
  the same moment`. Untagged. Without it, requests come one at a time.
- `Measured:`: its one item says how a time is measured and on which
  machine, untagged.
- `Response times:`: one tagged item per limit: what it holds for,
  by path or as a group, then the duration. Its path is
  `/performance/general/<tag>`.
- An item for a group names what it leaves out, e.g. `Every other
  page and call`.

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

Load:
- /planning/api/show-schedule: 50 tabs, each every minute.
- /planning/api/take-shift: 5 at the same moment.

Measured:
- On the server, from the request received to the end of its
  answer, on 4 cores, at the sizes above.

Response times:
- [export] /api/export-registrations: at most 5 s.
- [pages] Every other page and call: at most 300 ms.
```

## Grammar

The notation is the one of [README.md](README.md#grammar), as is `tag`;
`section-path` is the one of [model.md](model.md#grammar).

```
document    ::= sizes [ load ] measured times

sizes       ::= "Sizes:"          { "- " size "." }
size        ::= section-path ": " <how many> [ ", " <horizon> ]
              | section-path ": " <how many> " per " <owner>
                [ ", " <how many> " in the largest" ] [ ", " <horizon> ]
              | <input> ": " <how large>
load        ::= "Load:"           { "- " <path of a page or of a call> ": "
                                    <how many, how often> "." }
measured    ::= "Measured:"       "- " <from what to what, on which
                                  machine> "."
times       ::= "Response times:" limit { limit }
limit       ::= "- [" tag "] " ( timed { ", " timed } | <a group> )
                ": at most " <duration> "."
timed       ::= <path of a page, or of a call>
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

### The load

- All its items happen together, on data of the sizes, and the limits hold
  while they do.
- It is what the software bears without slowing down, not a limit: nothing
  refuses the request after it.
- Each operation is at once, so those of one instance may wait for each
  other, e.g. for a lock: the load shows it.

### What is timed

- **A call** of `api.md`: from its arrival to the end of its answer.
- **A page:** what the server sends when it opens, without the calls it
  starts.

So each request is timed once: an event of `ui.md` is timed by the call it
makes. `Measured:` may take the side of the person
instead, `in the browser, from the click to the display`: then a page is
timed until its calls on arrival are shown, a call until its outcome is.

Waiting for the outside is not counted: the answer to a fetch comes at
once, and a send is not part of the answer. A part of the software is not
the outside: its time counts.

### A limit

- It holds for every request the software accepts, so for the heaviest: the
  largest owner, the widest range, the largest input of `Sizes:`. A
  request that deserves more time has a limit of its own.
- It is on the usual time: the median of the same request repeated,
  on the machine of `Measured:`, doing nothing else but `Load:`, if any.
  `Measured:` may say
  stricter, e.g. `95 requests out of 100`.

### Obligations

- **Sizes:** each section of `model.md` whose values the state holds with
  no maximum number has a size, and each input that can be large.
- **Limits:** each page and call is under exactly one limit.

### What is not promised

- The occasional slow request: half of them may be slower than the median.
- A load that `Load:` does not say.
- What a person waits when a third party is slow: the delay in `Failure:`
  of `outbound.md` bounds it.

## Where it lives

- Optional. When present, one `performance.md`, at the top level
  only.

## What it holds

- By the silver rule, only the sizes, the load and the limits that matter.
- Sizes, load and times, never how they are met, e.g. an index: that is
  left open, and the tests check the times.

## Coverage

- `technical.md` has a level that observes the response times, on
  data seeded to the sizes, e.g. `Performance: pytest against
  PostgreSQL seeded to the sizes of performance.md`. The seed may write
  the data directly, without the operations, in a state that meets the
  invariants.
- With `Load:`, that level produces it while it times.
- A limit is covered on each page and call it holds for: one
  test each, on its heaviest request, citing its path, e.g.
  `/performance/general/pages`.
- The sizes are not cited: the seed follows them. The level checks,
  before timing, that the seeded data reaches each size.
