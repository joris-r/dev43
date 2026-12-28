# Writing performance.md

## Logic

How large the data grows, how many requests come together, and how fast the
software must answer then. The human states them, since you cannot guess
them; how to meet them is left to the code. The tests time the software on data of that
size, so that a slow read fails one.

## With the human

Ask the size of each new section of `model.md` whose values the state
holds with no maximum number; for a size per owner, ask how large the
largest is. A new page or call falls under the
limit of its group, unless the human sets another. Ask for a load only when
many requests come together, e.g. pages that load again every minute.

## Form

Optional, one at the top level, with only its anonymous section:

```
Sizes:
- /core/model/association: 500, after 5 years.
- /core/model/membership: 50 per association, 400 in the largest.
- <An input that can be large>: <how large>.

Load:
- /planning/api/show-schedule: 50 tabs, each every minute.

Measured:
- <From what to what>, on <machine>, at the sizes above.

Response times:
- [export] /api/export-registrations: at most 5 s.
- [pages] Every other page and call: at most 300 ms.
```

## Constraints

- Every section of `model.md` held with no maximum number has its size,
  in all or per owner, at a horizon. All the sizes hold at once. `50 per
  association` is 50 in each; when some are much larger, `400 in the
  largest`, the same owner for every size.
- A size refuses nothing: a refusal is a case of `operations.md`.
- Every page of `ui.md` and every call of `api.md` is under exactly one
  limit: a group says what it leaves out. An event is timed by the call it
  makes. A page is what the server sends when it opens, without its calls,
  unless `Measured:` is in the browser.
- `Load:`, optional, has one item per page or call that arrives while others
  run. All its items happen together, and the limits hold while they do. It
  refuses nothing. Without it, requests come one at a time.
- A limit holds for the heaviest request the software accepts, and on the
  median of its times. Waiting for a third party is not counted.
- Only the limits are tagged.
- `technical.md` has a test level that observes the response times, on
  data seeded to the sizes.

## Advice

- Give a request that deserves more time than its group its own limit,
  rather than raise that of the group.
