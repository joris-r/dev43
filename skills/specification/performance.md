# Writing performance.md

## Logic

How large the data grows, and how fast the software must answer at that
size. The human states both, since you cannot guess them; how to meet
them is left to the code. The tests time the software on data of that
size, so that a slow read fails one.

## With the human

Ask the size of each new section of `model.md` whose values the state
holds with no maximum number. A new page, run or call falls under the
limit of its group, unless the human sets another.

## Form

Optional, one at the top level, with only its anonymous section:

```
Sizes:
- /core/model/association: 500, after 5 years.
- /core/model/membership: 50 per association.
- <An input that can be large>: <how large>.

Measured:
- <From what to what>, on <machine>, at the sizes above.

Response times:
- [export] /api/export-registrations: at most 5 s.
- [pages] Every other page, run and call: at most 300 ms.
```

## Constraints

- Every section of `model.md` held with no maximum number has its size,
  in all or per owner, at a horizon.
- Every page and run of `ui.md` and every call of `api.md` is under
  exactly one limit: a group says what it leaves out.
- Only the limits are tagged.
- `technical.md` has a test level that observes the response times, on
  data seeded to the sizes.
- The times are for one request at a time: the load of concurrent
  requests is not covered.
