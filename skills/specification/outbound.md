# Writing outbound.md

Follow also Interfaces, in [SKILL.md](SKILL.md).

## Logic

The outside, or another part, can be slow, down or wrong, and the state must
stay right anyway. So a call is one of two kinds:

- a send carries out a change already stored: if it fails, the change
  stays;
- a fetch gets an input before an operation runs: if it fails, nothing
  runs.

Neither changes the state. An answer that must change it triggers a call
by the system in `api.md`, which runs an operation.

## Form

```
Part:
- /common/technical/<part>

Format:
- [<tag>] <How the requests are written, e.g. the sender of an email.>

Default failure:
- [<tag>] <Any other answer to a send, or none within <delay>: retried,
  dropped.>

Default delivery:
- [!<tag>] <What becomes of a send not finished when the software stops:
  sent again at the next start, or lost.>

## <What is sent>

After:
- <path of a case of an operation>

For each:
- `<value>`: a <type>, among <a set or a list>.

Request:
- [<tag>] <Channel, recipient, format, text /contents/<text>, showing
  <values>.>

Answers:
- [<tag>] <An answer, and what the software does on it.>

Failure:
- [<tag>] <Any other answer, or none within <delay>: retried, dropped.>

Delivery:
- [!<tag>] <What becomes of it when the software stops.>

## <What is fetched>

For:
- `<value>`: a <type>.

Request:
- [<tag>] <Request.>

Answers:
- [<tag>] <An answer: yields <value>, cached <duration>.>

Failure:
- [<tag>] <Any other answer, or none within <delay>: fails.>
```

## Constraints

- A send reads the inputs, the result and the state right after the
  change, also when it leaves later or is retried. After a deletion, it
  reads the values the operation returns.
- A case makes one send, or one per item of `For each:`, each with its own
  answer and failure. `For each:` only says who receives: a rule on them
  is in the operation or in a definition.
- `After:` cites the case of a transition. An operation run by an effect
  makes none: cite the case that runs it.
- Every call has its failure under `Failure:`, covering any unexpected
  answer and a delay. An answer matches at most one item of `Answers:`.
- The defaults are for the sends alone: a fetch has its own `Failure:`.
- `Delivery:` is only about a stop of the software: `Failure:` alone
  decides the retries. Without it, what a stop does is left open.
- A fetch yields a value of the input's type, or fails. "No value", e.g.
  no rate for that currency, is a value when the type allows it, and the
  operation decides on it. It has no `For:` when it needs no value.
- A delivery is tagged `!`, unless the project tests it.
- An answer that triggers a call of `api.md` names the values it
  carries: ``[accepted] An answer 200 with `payment`: sent.``
- A part without a screen calls another part here; the calls of a screen are
  in `ui.md`. The request cites the call of the `api.md` of that part, then
  each input that call does not give itself:
  `` - [call] Calls /stock/api/reserve with `order` from `order.id`, `product`. ``
  `Answers:` has the cases of the operation it runs, those with the same
  answer on one line, `- [reserved], [held]`. Any other answer, or none, is
  for `Failure:`: the operation may have run or not.

Place: one `outbound.md` per domain, or one at the top level, as the
project chooses; with several interfaces, one document each, e.g.
`outbound-worker.md`.

## Advice

- Ask the human what `Delivery:` says when a send lost at a stop, or one
  received twice, would do harm, e.g. an invoice.
- A send may arrive twice, when it is retried after no answer or sent
  again after a stop. When this would do harm, the request carries what
  lets the receiver recognize it, e.g. the id of the order.
