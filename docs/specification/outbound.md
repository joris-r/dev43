# outbound.md

The calls the software makes: an email, a third-party API, a part
with its own specification, a file. It follows the rules of
[the interfaces](README.md#interfaces).

A call is one of:

- a send: after a case of an operation, it carries the change out;
- a fetch: an interface makes it before running an operation, and its
  answer is an input of that operation.

`outbound.md` runs no operation. An answer that changes the state
runs one through `api.md`, as a call by the system.

## Skeleton

```
## General

- [<tag>] <Delivery of the sends, e.g. at least once.>
- [<tag>] <What holds for every call, e.g. its delay.>

## <What is sent>

After <case>.

- [<tag>] <Channel, recipient, format, text of `contents.md`.>
- [<tag>] <An answer, and what the software does on it.>
- [<tag>] <Its failure: retried, dropped.>

## <What is fetched>

For `<value>`: a <type>.

- [<tag>] <Request.>
- [<tag>] <An answer: yields <value>.>
- [<tag>] <Its failure: fails.>
```

## Sections

- `## General` comes first, then one section per call, named after
  what it sends or fetches.
- A send starts with `After <case>.`, the path of a case of an
  operation; several cases make `After any of:`, one per item.
- A fetch starts with `For <values>.`, each value the calling
  interface gives, with its type; a fetch needing none has no such
  line.
- Its lines follow, a bulleted list: the request first, then one line
  per answer.

## Sends

- A send leaves once the change of its case is stored, and reads the
  inputs, the result and the state after that change.
- Its request gives the channel, the recipient and the format, and
  cites the text of `contents.md` it sends.
- Its failure leaves the change of its case.
- Every send has a failure line: any answer it does not expect, or
  none within a delay, and what the software does then, e.g. retried
  3 times, then dropped.
- `## General` says how the sends are delivered: at least once,
  surviving a stop of the software, or at most once. A send may
  differ on a line of its own, e.g. `[!delivery] At most once.`
- The delivery is tagged `!`, checked in review, unless the project
  tests it, e.g. by stopping the software between the change and the
  send.

## Fetches

- An interface fetches after checking the types of its inputs, then
  runs its operation with the answer.
- It binds the fetch as the source of an input, by its path, with the
  values of its `For` line:
  `` `rate`: from /outbound/exchange-rate with `currency` ``.
- An answer yields a value of the input's type, or fails. An answer
  meaning no value, e.g. no rate for that currency, yields one when
  the type allows it; the operation decides on it by a guard.
- Every fetch has a failure line: any answer it cannot read as a
  value, or none within a delay.
- A failed fetch reaches no operation; the calling interface answers
  it as it answers a call that reaches no operation.
- An answer line may end with `cached <duration>`: for that long, a
  fetch with the same values of its `For` line yields the same value
  and sends no request.

## Answers

- An answer that changes the state is the trigger of a call by the
  system in `api.md`, by its path. Its line names the values it
  carries, e.g. ``[accepted] An answer 200 with `payment`: sent.``;
  an input of the operation takes one by its name:
  `[paid] On /outbound/payment/accepted. Runs
  /orders/operations/record-payment.`
- A callee with its own specification, e.g. a part released apart, is
  cited by the path of its call in `api.md`, in place of a channel
  and a format. Each answer of that call has its line, tagged with
  the answer's tag, and `request` and `failed` are reserved: the tags
  are exactly `request`, the answers' tags and `failed`.
- A callee without one, e.g. a third-party API, is described by its
  channel, its format and its answers.

A general section, a send, a fetch, and a send to a part with its own
specification:

```
## General

- [!delivery] Sends are delivered at least once, through an outbox
  stored with the change.

## Welcome email

After /accounts/operations/sign-up/created.

- [message] Email to `<account>`'s email, text /contents/welcome,
  showing `<account>`'s name.
- [sent] An answer 2xx from the mail service.
- [failed] Any other answer, or none within 10 s: retried 3 times,
  1 min apart, then dropped.

## Exchange rate

For `currency`: a /shop/model/currency.

- [request] GET `https://rates.example.com/latest?base=EUR`, JSON.
- [rate] An answer 200 with a rate for `currency`: yields it, cached
  1 h.
- [none] An answer 200 without it: yields no rate.
- [failed] Any other answer, or none within 2 s: fails.

## Invoice

After /orders/operations/checkout/placed.

- [request] /billing/api/create-invoice, with `<order>`'s total.
- [created] Sent.
- [over-limit] Dropped.
- [failed] Any other answer, or none within 5 s: retried 3 times,
  then dropped.
```

## Where the outbound calls live

- The project chooses: one `outbound.md` per domain when its domains
  have calls of their own, or one top-level `outbound.md`.
- `_outbound/README.md`, the map of a large interface, lists the
  calls.
