# outbound.md

What the software, or one of its [parts](technical.md#parts), sends out: to
the outside, e.g. an email, a third-party API, a file; or to another part,
e.g. the orders asking the stock. It follows the rules of
[the interfaces](interfaces.md). The calls of a screen are in
[ui.md](ui.md): their answers change what it shows.

A call is one of:

- a send: after a case of an operation, it carries the change out;
- a fetch: an interface makes it before running an operation, and its
  answer is an input of that operation.

What is called can be slow, down or wrong, and the state stays right
anyway: a failed send leaves a change already stored, a failed fetch
runs nothing.

`outbound.md` runs no operation. An answer that changes the state
runs one through `api.md`, as a call by the system.

The [grammar](#grammar) gives the form, the [semantics](#semantics) the
steps of a send and of a fetch.

## Skeleton

```
Part:
- <part>

Format:
- [<tag>] <How the requests are written, e.g. the sender of an email.>

Default failure:
- [<tag>] <Any other answer to a send, or none in a delay: retried,
  dropped.>

Default delivery:
- [!<tag>] <What becomes of a send not finished when the software
  stops.>

## <What is sent>

After:
- <case>

For each:
- `<value>`: a <type>, among <a set or a list>.

Request:
- [<tag>] <Channel, recipient, format, text /contents/<text>, showing
  <values>.>

Answers:
- [<tag>] <An answer, and what the software does on it.>

Failure:
- [<tag>] <Any other answer, or none in a delay: retried, dropped.>

Delivery:
- [!<tag>] <What becomes of it when the software stops.>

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

- The anonymous section, when needed, holds `Part:`, `Format:`,
  `Default failure:` and `Default delivery:`, in this order. `Part:`, the part that makes
  the calls, is there when the software has
  [several parts](interfaces.md#parts-and-interfaces). Then one section per
  call, named after what it sends or fetches.
- A send starts with `After:`, the paths of the cases of operations
  it follows, one per item; then `For each:`, when it is made several
  times.
- A fetch starts with `For:`, each value the calling interface gives,
  with its type; a fetch needing none has no `For:`.
- Then `Request:`, its one tagged item, `Answers:`, one tagged item
  per answer, and `Failure:`, its one tagged item. A send may end with
  `Delivery:`, its one tagged item.
- `Default failure:` and `Default delivery:` are for the sends that have no
  clause of their own. A fetch always has its own `Failure:`.

## Requests

- `Format:` says how the requests are written and what they all carry,
  e.g. the sender of an email, or the key a third-party API asks for.
- A request gives the channel, the recipient and the format, and
  cites the text of `contents.md` it sends, then the values it shows:
  `text /contents/welcome, showing <values>`. The text
  [shows no other](contents.md#what-a-text-may-say).

## Calls to another part

- The request cites the call of the `api.md` of that part, then the inputs it
  gives: ``Calls /stock/api/reserve with `order` from `order.id`, `product`.``
  It gives every input that the call does not give itself.
- `Answers:` has one item per case of the operation that call runs, tagged
  with the case. Cases with the same answer share it: `- [reserved], [held]`.
- Any other answer, e.g. a refusal of its `Invalid:`, or none, is for
  `Failure:`. The operation may have run or not.
- To the instances of a part, `For each:` says which ones, from the state of
  the sender. A message shown on a screen has no call to cite: it is a
  [trigger of `ui.md`](ui.md#events).

```
## Reserve

After:
- /orders/operations/place-order/placed

Request:
- [call] Calls /stock/api/reserve with `order` from `order.id`, `product`
  from `order.product`, `quantity` from `order.quantity`.

Answers:
- [held], [reserved] The stock is held, for `order`.
- [refused], [short] It is not, for `order`.

Failure:
- [failed] Any other answer, or none within 5 s: sent again every minute,
  until one comes.
```

## Sends

- A case makes one send, or one per item of `For each:`, e.g. an email
  to each participant of a meeting. Each has its own request, answer and
  failure.
- `For each:` names the item and says where it is taken from: the
  inputs, the result or the state after the change. It only says who
  receives: a rule, e.g. "those who accept emails", is in the operation,
  which returns them, or in a definition of `model.md`.
- `Failure:` says what the software does on any answer it does not
  expect, or on none within a delay, e.g. retried 3 times, then dropped.
  When something waits for the answer, a drop leaves it waiting forever.
- `Delivery:` says what becomes of a send not finished when the software
  stops, e.g. sent again at the next start, or lost. Without it, this is
  left open.
- The tag of `Delivery:` is a `!` one, checked in review, unless the
  project tests it, e.g. by stopping the software between the change and
  the send.

## Fetches

- An interface fetches after checking its other inputs, then
  runs its operation with the answer.
- It binds the fetch as the source of an input, by its path, with the
  values of its `For:`:
  `` `rate`: from /outbound/exchange-rate with `currency` ``.
- An answer yields a value of the input's type, or fails. An answer
  meaning no value, e.g. no rate for that currency, yields one when
  the type allows it; the operation decides on it by a guard.
- `Failure:` covers any answer it cannot read as a value, or none
  within a delay.
- A failed fetch reaches no operation; the calling interface answers
  it, under its own `Failure:`, in `api.md` or `ui.md`.
- An answer may end with `cached <duration>`: for that long, a fetch
  with the same values of its `For:` yields the same value and sends
  no request.

## Answers that change the state

An answer that changes the state is the trigger of a call by the
system in `api.md`, by its path: `[paid] On /outbound/payment/accepted.`,
under `Trigger:`. It names the values it carries, e.g.
``[accepted] An answer 200 with `payment`: sent.``; an input of the
operation takes one by its name.

An anonymous section, two sends and a fetch:

```
Format:
- [from] An email is from `shop@example.com`, by the mail service.

Default failure:
- [failed] Any other answer to a send, or none within 10 s: retried 3
  times, 1 min apart, then dropped.

Default delivery:
- [!stop] A send not finished when the software stops is sent again at
  the next start.

## Welcome email

After:
- /accounts/operations/sign-up/created

Request:
- [message] Email to `<account>`'s email, text /contents/welcome,
  showing `<account>`'s name.

Answers:
- [sent] An answer 2xx.

## Recall email

After:
- /shop/operations/recall/recalled

For each:
- `buyer`: a /accounts/model/account, among `buyers`.

Request:
- [message] Email to `buyer`'s email, text /contents/recall, showing the
  name of `product`.

Answers:
- [sent] An answer 2xx.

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
```

## Grammar

The notation is the one of [README.md](README.md#grammar), as is `tag`;
`type` is the one of [model.md](model.md#grammar), `case-path` the one of
[operations.md](operations.md#grammar). In `_outbound/`, each section is a
file, its title in place of the heading.

```
document    ::= [ anonymous ] { section }
anonymous   ::= [ part ] [ format ] [ default-failure ]
                [ default-delivery ]
section     ::= send | fetch
send        ::= "## " <name>
                after [ for-each ] request [ answers ]
                [ failure ] [ delivery ]
fetch       ::= "## " <name>
                [ for ] request answers failure

part        ::= "Part:"        "- /common/technical/" <part>
format      ::= "Format:"      { "- " [ "[" tag "] " ] <format> }
after       ::= "After:"       "- " case-path { "- " case-path }
for-each    ::= "For each:"    "- `" <value> "`: a " type ", among "
                               <a set or a list> "."
for         ::= "For:"         { "- `" <value> "`: a " type "." }
request     ::= "Request:"     "- [" tag "] " ( <request> | part-call )
part-call   ::= "Calls " call-path
                [ " with " binding { ", " binding } ] "."
binding     ::= "`" <input> "`" [ " from " <source> ]
call-path   ::= [ "/" <domain> ] "/api" [ "-" <interface> ]
                "/" <section>
answers     ::= "Answers:"     { "- " tags " " answer }
tags        ::= "[" tag "]" { ", [" tag "]" }
answer      ::= <answer> ": " outcome [ ", cached " <duration> ] "."
              | <answer, then what the software does on it>
outcome     ::= "yields " <value> | "fails"
failure     ::= "Failure:"     "- [" tag "] " <any other answer, or none
                               within a delay, and what is done>
delivery    ::= "Delivery:"    "- [" tag "] " <what becomes of it>
default-failure
            ::= "Default failure:"
                               "- [" tag "] " <as for failure>
default-delivery
            ::= "Default delivery:"
                               "- [" tag "] " <as for delivery>
```

- `yields`, `fails` and `cached` are in a fetch.
- Several `tags` share an answer only for a `part-call`.
- Every send has a `failure`, its own or the default.

## Semantics

### A send

1. **Start:** a transition of a case of `After:` starts one send, or one
   per item of `For each:`. The items and all the values the request
   reads are taken now: the inputs, the result and the state after this
   transition, before any other.
2. **Request:** it leaves after the transition, written as `Format:`
   says.
3. **Answer:** the item of `Answers:` that it matches says what is done.
   When it matches none, or none comes within the delay, `Failure:`, or
   else the default, says it: a retry goes back to step 2 with the same values; a drop ends the
   send.

An operation run by an effect makes no transition of its own, so no send
follows its cases: `After:` cites the case that runs it.

### A fetch

A fetch is a step of [a call](api.md#steps) or of a run of `ui.md`:

1. it takes the values of its `For:`, and reads nothing else;
2. when an answer `cached` for these values still holds, it yields the
   same value, without a request;
3. otherwise the request leaves, and the item its answer matches yields a
   value, or fails; `Failure:` is for any other answer, or none.

It changes nothing. The fetches of one call are made in any order.

### Obligations

- **Answers:** an answer matches at most one item of `Answers:`.
- **Values:** each value a request reads has a value where it is read, as
  for a
  [definition](README.md#obligations-of-a-definition). E.g. a send after a deletion
  reads no field of the deleted entity: the operation returns it.
- **Types:** a fetch yields a value of the type of the input it gives.

### What follows

- The state may have changed when a send arrives: it says what was true
  after its transition.
- Sends arrive in any order, those of one transition included.
- A send may arrive twice: when it is retried after no answer, since the
  first may have arrived, or sent again after a stop. Its answers may then
  come twice too, each an occurrence of the trigger it is in `api.md`.
- A send that fails leaves the change of its case. When someone must know,
  its failure triggers a call by the system.

## Where the outbound calls live

- The project chooses: one `outbound.md` per domain when its domains
  have calls of their own, or one top-level `outbound.md`. With several
  [interfaces](interfaces.md#parts-and-interfaces), each has its document,
  e.g. `outbound-worker.md`.
- `_outbound/README.md`, the map of a large interface, lists the
  calls under `Sections:`.
