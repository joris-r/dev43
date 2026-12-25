# outbound.md

The calls the software makes: an email, a third-party API, a part
with its own specification, a file. It follows the rules of
[the interfaces](README.md#interfaces).

A call is one of:

- a send: after a case of an operation, it carries the change out;
- a fetch: an interface makes it before running an operation, and its
  answer is an input of that operation.

The outside can be slow, down or wrong, and the state stays right
anyway: a failed send leaves a change already stored, a failed fetch
runs nothing.

`outbound.md` runs no operation. An answer that changes the state
runs one through `api.md`, as a call by the system.

## Skeleton

```
Statements:
- [<tag>] <Delivery of the sends, e.g. at least once.>
- [<tag>] <What holds for every call, e.g. its delay.>

## <What is sent>

After:
- <case>

Request:
- [<tag>] <Channel, recipient, format, text of `contents.md`.>

Answers:
- [<tag>] <An answer, and what the software does on it.>

Failure:
- [<tag>] <Any other answer, or none in a delay: retried, dropped.>

## <What is fetched>

For:
- `<value>`: a <type>.

Request:
- [<tag>] <Request.>

Answers:
- [<tag>] <An answer: yields <value>.>

Failure:
- [<tag>] <Any other answer, or none in a delay: fails.>
```

## Sections

- The anonymous section, when needed, holds `Statements:`. Then one
  section per call, named after what it sends or fetches.
- A send starts with `After:`, the paths of the cases of operations
  it follows, one per item.
- A fetch starts with `For:`, each value the calling interface gives,
  with its type; a fetch needing none has no `For:`.
- Then `Request:`, its one tagged item, `Answers:`, one tagged item
  per answer, and `Failure:`, its one tagged item.

## Sends

- A send leaves once the change of its case is stored, and reads the
  inputs, the result and the state after that change.
- Its request gives the channel, the recipient and the format, and
  cites the text of `contents.md` it sends.
- Its failure leaves the change of its case.
- Every send has a failure, under `Failure:`: any answer it does not
  expect, or none within a delay, and what the software does then, e.g. retried
  3 times, then dropped.
- The anonymous section says how the sends are delivered: at least
  once, surviving a stop of the software, or at most once. A send may
  differ by a statement of its own, under `Statements:`, e.g.
  `[!delivery] At most once.`
- The delivery is tagged `!`, checked in review, unless the project
  tests it, e.g. by stopping the software between the change and the
  send.

## Fetches

- An interface fetches after checking its other inputs, then
  runs its operation with the answer.
- It binds the fetch as the source of an input, by its path, with the
  values of its `For:`:
  `` `rate`: from /outbound/exchange-rate with `currency` ``.
- An answer yields a value of the input's type, or fails. An answer
  meaning no value, e.g. no rate for that currency, yields one when
  the type allows it; the operation decides on it by a guard.
- Every fetch has a failure, under `Failure:`: any answer it cannot
  read as a value, or none within a delay.
- A failed fetch reaches no operation; the calling interface answers
  it, under `Failure:` in `api.md`, `No answer:` in `ui.md`.
- An answer may end with `cached <duration>`: for that long, a fetch
  with the same values of its `For:` yields the same value and sends
  no request.

## Answers

- An answer that changes the state is the trigger of a call by the
  system in `api.md`, by its path. It names the values it carries,
  e.g. ``[accepted] An answer 200 with `payment`: sent.``; an input
  of the operation takes one by its name, under the call's
  `Trigger:`: `[paid] On /outbound/payment/accepted.`
- A callee with its own specification, e.g. a part released apart, is
  cited by the path of its call in `api.md`, in place of a channel
  and a format. `Answers:` holds one item per answer of that call, those
  of its `Invalid:` included, tagged with the answer's tag, and no other.
- A callee without one, e.g. a third-party API, is described by its
  channel, its format and its answers.

An anonymous section, a send, a fetch, and a send to a part with
its own specification:

```
Statements:
- [!delivery] Sends are delivered at least once, through an outbox
  stored with the change.

## Welcome email

After:
- /accounts/operations/sign-up/created

Request:
- [message] Email to `<account>`'s email, text /contents/welcome,
  showing `<account>`'s name.

Answers:
- [sent] An answer 2xx from the mail service.

Failure:
- [failed] Any other answer, or none within 10 s: retried 3 times,
  1 min apart, then dropped.

## Exchange rate

For:
- `currency`: a /shop/model/currency.

Request:
- [query] GET `https://rates.example.com/latest?base=EUR`, JSON.

Answers:
- [rate] An answer 200 with a rate for `currency`: yields it, cached
  1 h.
- [none] An answer 200 without it: yields no rate.

Failure:
- [failed] Any other answer, or none within 2 s: fails.

## Invoice

After:
- /orders/operations/checkout/placed

Request:
- [invoice] /billing/api/create-invoice, with `<order>`'s total.

Answers:
- [created] Sent.
- [over-limit] Dropped.

Failure:
- [unanswered] Any other answer, or none within 5 s: retried 3 times,
  then dropped.
```

## Where the outbound calls live

- The project chooses: one `outbound.md` per domain when its domains
  have calls of their own, or one top-level `outbound.md`.
- `_outbound/README.md`, the map of a large interface, lists the
  calls under `Sections:`.
