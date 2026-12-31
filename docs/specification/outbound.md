# outbound.md

What the software, or one of its [parts](technical.md#parts), sends out: to
the outside, e.g. an email, a third-party API, a file; or to another part,
e.g. the orders asking the stock. It is an [interface](interfaces.md), and
follows what is said there. The calls of a screen are in
[ui.md](ui.md): their answers change what it shows.

A call is one of:

- a **send**: after a case of an operation, it carries the change out;
- a **fetch**: an interface makes it before running an operation, and its
  answer is an input of that operation.

What is called can be slow, down or wrong, and the state stays right
anyway: a failed send leaves a change already stored, a failed fetch
runs nothing.

## Syntax

### Skeleton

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

- The anonymous section is there when needed. Then comes one section per
  call, named after what it sends or fetches.
- A send starts with `After:`, the paths of the cases of operations
  it follows; then `For each:`, when it is made several times.
- A fetch starts with `For:`, each value the calling interface gives,
  with its type; a fetch needing none has no `For:`.
- `Default failure:` and `Default delivery:` are for the sends that have no
  clause of their own. A fetch always has its own `Failure:`.

### Requests

- `Format:` says how the requests are written and what they all carry,
  e.g. the sender of an email, or the key a third-party API asks for.
- A request gives the channel, the recipient and the format, and
  cites the text of `contents.md` it sends, then the values it shows:
  `text /contents/welcome, showing <values>`. The text
  [shows no other](contents.md#what-a-text-may-say).
- `For each:` names the item and says where it is taken from: the
  inputs, the result or the state after the change.

### Answers

- An answer names the values it carries, e.g.
  ``[accepted] An answer 200 with `payment`: sent.``
- That of a fetch `yields` a value or `fails`. It may end with
  `cached <duration>`, how long it holds.
- `Failure:` says what the software does on any other answer, or on none within
  a delay, e.g. retried 3 times, then dropped.
- `Delivery:` says what becomes of a send not finished when the software
  stops, e.g. sent again at the next start, or lost. Its tag is a `!` one,
  checked in review, unless the project tests it, e.g. by stopping the software
  between the change and the send.

### Calls to another part

- The request cites the call of the `api.md` of that part, then the inputs it
  gives: ``Calls /stock/api/reserve with `order` from `order.id`, `product`.``
- `Answers:` has one item per case of the operation that call runs, tagged
  with the case. Cases with the same answer share it: `- [reserved], [held]`.
  Any other answer, e.g. a refusal of its `Invalid:`, or none, is for
  `Failure:`.
- A message shown on a screen has no call to cite: it is a
  [trigger of `ui.md`](ui.md#triggers).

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

### Grammar

The notation is the one of [README.md](README.md#grammar), as are `tag` and
`tags`; `part` and `call-path` are those of
[interfaces.md](interfaces.md#grammar), `type` the one of
[model.md](model.md#grammar), `case-path` the one of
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

format      ::= "Format:"      { "- " [ "[" tag "] " ] <format> }
after       ::= "After:"       "- " case-path { "- " case-path }
for-each    ::= "For each:"    "- `" <value> "`: a " type ", among "
                               <a set or a list> "."
for         ::= "For:"         { "- `" <value> "`: a " type "." }
request     ::= "Request:"     "- [" tag "] " ( <request> | part-call )
part-call   ::= "Calls " call-path
                [ " with " binding { ", " binding } ] "."
binding     ::= "`" <input> "`" [ " from " <source> ]
answers     ::= "Answers:"     { "- " tags " " answer }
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

## Well-formedness

The conditions on every document are in
[README.md](README.md#well-formedness), those on every interface in
[interfaces.md](interfaces.md#well-formedness); here are those of the sends and
the fetches.

`/specification/interfaces/interfaces` also requires:

- No line runs an operation.
- `After:` cites cases of operations.
- A call has a tagged item under `Request:`.
- When it starts with `Calls <path>`, the path is a call of another part,
  each input that the call does not give itself is given, and `Answers:` has
  the cases of its operation, and no other tag.
- A call has `Failure:`; for a send, it may be a default.
- `Failure:` and `Delivery:`, and their defaults, hold one tagged item
  each.
- `For each:` and `Delivery:` are only in a send.

`/specification/unchecked` also lists:

- A fetch has `Answers:`.
- `yields`, `fails` and `cached` are only in a fetch.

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
   else the default, says it: a retry goes back to step 2 with the same
   values; a drop ends the send.

- A case makes one send, or one per item of `For each:`, e.g. an email
  to each participant of a meeting. Each has its own request, answer and
  failure.
- To the instances of a part, `For each:` says which ones, from the state of
  the sender.
- An operation run by an effect makes no transition of its own, so no send
  follows its cases: `After:` cites the case that runs it.
- Without `Delivery:`, what becomes of a send not finished is left open.

### A fetch

A fetch is a step of [a call](api.md#steps) or of a run of `ui.md`, whose
input cites it by its path, with the values of its `For:`:

1. it takes these values, and reads nothing else;
2. when an answer `cached` for these values still holds, it yields the
   same value, without a request;
3. otherwise the request leaves, and the item its answer matches yields a
   value, or fails; `Failure:` is for any other answer, or none.

It changes nothing. The fetches of one call are made in any order. The calling
interface answers a failed one, under its own `Failure:`.

An answer meaning no value, e.g. no rate for that currency, yields one when
the type allows it: the operation decides on it by a guard.

### Answers that change the state

`outbound.md` runs no operation. An answer that changes the state is the
trigger of a call by the system in `api.md`, by its path:
`[paid] On /outbound/payment/accepted.`, under `Trigger:`. An input of the
operation takes a value the answer carries by its name.

### What follows

- The state may have changed when a send arrives: it says what was true
  after its transition.
- Sends arrive in any order, those of one transition included.
- A send may arrive twice: when it is retried after no answer, since the
  first may have arrived, or sent again after a stop. Its answers may then
  come twice too, each an occurrence of the trigger it is in `api.md`.
- A send that fails leaves the change of its case. When someone must know,
  its failure triggers a call by the system.
- When something waits for the answer of a send, a drop leaves it waiting
  forever.

### Obligations

- [outbound] The sends and the fetches fit their operations:
  - a send reads only the inputs and the result of its case, and the state
    after it;
  - `For each:` holds no rule, e.g. "those who accept emails": it is in the
    operation, which returns them, or in a definition of `model.md`;
  - an answer matches at most one item of `Answers:`;
  - when a send follows a case of an operation that an effect runs, it also
    follows the case that runs it, or the human is asked;
  - a fetch yields a value of the type of the input it gives.
- [repeated] When a send may arrive twice and one of its answers triggers a
  call of `api.md`, a second call with the same values meets a case meant for
  it, or leaves the state as one does.

### What a test establishes

- A request: after the case, or for the fetch, what leaves, to whom, with which
  values.
- An answer or a failure: given by a stand-in for what is called, what the
  software does on it. For a fetch, the value the operation gets, or that it
  does not run.
- `cached`: a second fetch in that time sends no request.

## Advice

- `_outbound/README.md`, the map of a large interface, lists the
  calls under `Sections:`.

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
