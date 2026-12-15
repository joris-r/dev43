# Trial: shipping quote

A second test case in the form of
[docs/specification/](../../../docs/specification/README.md) and
[layout-v5.md](../layout-v5.md): [docs/](docs/README.md), updated to
the form of 2026-12-15. No state: one operation, a pure function.
No domain, an HTTP API and a command line, sum types.

## Reading test

1. What does a 2.5 kg box of 40 × 30 × 20 cm cost to Germany?
2. Can a tube go express to Japan?
3. What does the website get for a letter with no `kind`?

## Sum type, as tried

```
## Parcel

What a customer sends.

One of:
- `letter`, an envelope up to 2 cm thick and 500 g.
- `box: /model/box`
- `tube: /model/tube`
```

A variant is a name, with a type when it carries data; a product
variant has a section of its own. `one of a, b, c` is the sum whose
variants carry nothing: Service and Zone are written as sums.

## Findings

1. No state: `model.md` has no state type, `operations.md` no Initial
   state. "The state of a domain is one type" needs "at most".
   Closed: "when it stores anything".
2. `Change: skip.` on every case: noise when nothing is stored.
   Closed: a case without `Effect:` changes nothing.
3. A guard matches a variant in prose: "When `parcel` is a letter",
   "a box or a tube whose weight is over 30 kg". It reads well; the
   fields of the variant are reached as "its weight". No rule needed
   yet.
4. The result is already a sum, by case: Quote returns a price in two
   cases, none in three. A result type "quote or refusal" would repeat
   the cases. Sums serve inputs and stored data.
5. How a sum travels is the interface's: a `kind` field in JSON, a
   word of the command line (`[parcel]` of `api.md`). As the normal
   form, the process needs no rule. Closed, in `model.md`.
6. Constant tables (prices by zone and service) read best as Markdown
   tables, which the layout does not mention. One definition names
   three values (`[base]`): **base price**, **price per kilogram**,
   **delivery days**.
   Closed: a definition may be a table, one value per column.
7. No domain: everything at the top level, paths `/model/box`,
   `/operations/quote/too-heavy`. The path rule names a domain.
   Closed: one domain at the top level, paths without a domain.
8. Two interfaces of one operation in one `api.md` (HTTP and command
   line): one section per operation does not fit; written as two
   sections, `Quote` and `Quote, by command`.
   Closed: two calls of one operation are two sections.
9. A refusal returns none; what the caller needs (`max_kg`) is the
   interface's text. Fine while it is a constant.
10. No entity: the entity rules stay silent, as they should.
