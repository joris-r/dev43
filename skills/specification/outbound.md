# Writing outbound.md

Follow also Interfaces, in [SKILL.md](SKILL.md).

## Logic

The outside can be slow, down or wrong, and the state must stay right
anyway. So a call is one of two kinds:

- a send carries out a change already stored: if it fails, the change
  stays;
- a fetch gets an input before an operation runs: if it fails, nothing
  runs.

Neither changes the state. An answer that must change it triggers a call
by the system in `api.md`, which runs an operation.

## Form

```
Statements:
- [!delivery] <Delivery of the sends: at least once, surviving a stop of
  the software, or at most once.>

## <What is sent>

After:
- <path of a case of an operation>

Request:
- [<tag>] <Channel, recipient, format, text /contents/<text>.>

Answers:
- [<tag>] <An answer, and what the software does on it.>
- [<tag>] <Any other answer, or none within <delay>: retried, dropped.>

## <What is fetched>

For:
- `<value>`: a <type>.

Request:
- [<tag>] <Request.>

Answers:
- [<tag>] <An answer: yields <value>, cached <duration>.>
- [<tag>] <Any other answer, or none within <delay>: fails.>
```

## Constraints

- A send reads the inputs, the result and the state after the change.
- Every call has a failure answer, last, covering any unexpected answer
  and a delay.
- A fetch yields a value of the input's type, or fails. "No value", e.g.
  no rate for that currency, is a value when the type allows it, and the
  operation decides on it. It has no `For:` when it needs no value.
- A delivery is tagged `!`, unless the project tests it. A send that
  differs from the others says so under its own `Statements:`.
- An answer that triggers a call of `api.md` names the values it
  carries: ``[accepted] An answer 200 with `payment`: sent.``
- A callee with its own specification, e.g. a part released apart: the
  request, tagged `request`, starts with the path of its call,
  `/billing/api/create-invoice`, and the answers are tagged exactly as
  that call's, plus `failed`.

Place: one `outbound.md` per domain, or one at the top level, as the
project chooses.
