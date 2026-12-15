# performance.md

How large the data grows, and how fast the software answers at that
size. The human states both: the agent cannot guess them. Tests then
check the times against data of that size, so a slow read, e.g. one
without an index, fails a test.

## Skeleton

```
# Performance

## Sizes

- <Path of a section of model.md>: <how many, at a horizon>.
- <An input that can be large>: <how large>.

## Response times

Measured <where, from what to what>, on <machine>, at the sizes above.

- [<tag>] <Pages, runs or calls>: at most <duration>.
```

## Sections

- `## Sizes`, then `## Response times`.
- `## Sizes`: one line per section of `model.md` whose values the
  state holds with no maximum number, e.g. an entity: its path, then
  how many, in all or per owner, at a horizon, e.g. `after 5 years`.
  Then one line per input that can be large, e.g. an uploaded file.
  Its lines carry no tag.
- `## Response times`: one line first says how a time is measured and
  on which machine, untagged. Then one tagged line per limit: what
  it holds for, by path or as a group, then the duration: the pages
  and the runs of `ui.md`, the calls of `api.md`.
- A line for a group names what it leaves out, e.g. `Every other
  page, run and call`: each is under exactly one limit.

## Where it lives

- Optional. When present, one `performance.md`, at the top level
  only.
- A part with its own specification has its own.

## What it holds

- By the silver rule, only the sizes and the limits the human cares
  about.
- Sizes and times, never how they are met, e.g. an index: that is
  left to the agent, and the tests check it.
- One request at a time: the load of concurrent requests is not
  covered.

## Coverage

- `technical.md` has a level that observes the response times, on
  data seeded to the sizes, e.g. `Performance: pytest against
  PostgreSQL seeded to the sizes of performance.md`.
- A limit is covered on each page, run and call it holds for: one
  test each, citing its path, e.g.
  `/performance/response-times/pages`.
- The sizes are not cited: the seed follows them. The level checks,
  before timing, that the seeded data reaches each size.

A web application where associations plan the shifts of their
members:

```
# Performance

## Sizes

- /core/model/association: 500, after 5 years.
- /core/model/membership: 50 per association.
- /planning/model/slot: 20 per association.
- /planning/model/registration: 2 per member per week, kept 5 years.
- /planning/model/absence: 10 per member per year, kept 5 years.

## Response times

Measured on the server, from the request received to the end of its
answer, on 4 cores, at the sizes above.

- [export] /api/export-registrations: at most 5 s.
- [pages] Every other page, run and call: at most 300 ms.
```
