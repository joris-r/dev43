# Interfaces

An interface is the border of one [part](technical.md#parts), or of the
whole software when it has one part: the messages and the acts of people it
takes, the operations they run, and the messages it sends. `ui.md`, `api.md`
and `outbound.md` are the interfaces.

- An interface cites operations; an operation never cites an
  interface.
- It runs only operations of its own part. To use another part, it calls the
  `api.md` of that part, as
  [Parts and interfaces](#parts-and-interfaces) says.
- The interfaces hold no condition on the state, so that a rule holds
  however the operation is called.
- An operation that no interface runs is allowed: the model and the
  operations say what may happen, the interfaces what does.
- Its anonymous section, when needed, holds what holds for every
  section. A clause that a run, a call or a send may replace with its own
  says so by its name:

  | | `ui.md` | `api.md` | `outbound.md` |
  |---|---|---|---|
  | the source of the inputs | `Default inputs:` | `Default inputs:` | — |
  | the answers to a case | `Default outcomes:` | `Default answers:` | — |
  | a failure, or no answer | `Default failure:` | `Default failure:` | `Default failure:` |
  | a send not finished | — | — | `Default delivery:` |

  The others always hold: `Rules:`, `Format:` and `Invalid:` add up with
  what the section says.
- It gives every input of the operation it runs, the caller included,
  e.g. `session`, and `now` when the operation takes it.
- It maps what it receives to inputs by type alone, e.g. a language
  kept by the browser that is not a /model/language is read as no
  `language`. A condition on the state is a guard of the operation.
- A value not of its input's type reaches no operation: the interface
  says what it answers.
- A call that no guard of its operation accepts has no transition either:
  the interface says what it answers, under `Invalid:`, by a condition
  that reads only the values of the inputs, e.g. "When `b` is 0".
  - It reads no state, no field of an entity, and no input a fetch
    gives: a refusal that depends on these is a case of the operation.
  - Together, the types and these conditions cover every such call.
  - The guard still protects the state: the condition only gives the
    answer. A definition of `model.md` that both call keeps them alike.
- A page may be unable to check a value it sends to another part, e.g. the
  content of a file: it leaves that to the `Invalid:` of the `api.md`, and
  answers the refusal under its own `Failure:`.
- An input may come from a fetch of `outbound.md`, made once the
  other inputs are checked, their types and the conditions of
  `Invalid:`. A failed fetch reaches no operation: the interface says
  what it answers, under `Failure:`. A page that calls the `api.md` answers
  it under its own `Failure:` too, with the tag of the `Failure:` of the
  `api.md` when it tells it apart, as it does for a refusal of `Invalid:`.
- Serving a static page or asset runs no operation. In `ui.md`, the
  route of a page says it; in `api.md`, a static file something
  outside relies on is a call without `Runs:`.
- What runs an operation, or calls one of another part, holds only its
  binding and one tag
  per case of the operation, the tag naming the case: its tags name
  exactly the cases. Cases with the same answer share its line,
  `- [member], [other]`, each keeping its own path. What is not a
  case, e.g. no answer in `ui.md`, has a clause of its own. A default
  answer holds for every operation with a case of that tag, unless the run
  or the call has its own line for it, giving another answer. It suits a
  guard several operations share, e.g. `[unauthenticated]`.
- The line of an `unspecified` case says `Unspecified.`
- An interface does not restate what the model and the operations
  say, e.g. that a chosen value stays until changed.

## Parts and interfaces

- Each document of an interface is one interface: its anonymous section
  holds for it alone, but in [`common`](#what-common-gives), and what a
  rule says of `ui.md`, `api.md` or `outbound.md` holds for each.
- When the software has several [parts](technical.md#parts), an interface
  is of one part, which its anonymous section names first: `Part:`, then
  `- /common/technical/server`.
- Several interfaces of a kind in one domain each have a name of their
  own, after the kind: `api-public.md` and `api-worker.md`, or
  `_ui-admin/`. The title and the paths follow: `# Board: api-worker`,
  `/api-worker/create-task`. The name is the interface's, not the
  part's: one part may have two.
- Calls of different natures are different interfaces, also in software
  in one part: HTTP and a command line are `api-http.md` and
  `api-cli.md`, each with its own `Format:` and `Invalid:`.
- Programs that share the data of a part are interfaces of that part, e.g.
  a server and a command line on one database.
- Between two parts, or two instances of one, there are only messages, on
  one of the [channels](technical.md#channels):
  - the `api.md` of a part lists every call it accepts, those of the other
    parts included;
  - `ui.md` calls it by an event: `calls /api-http/book`;
  - `outbound.md` calls it by a send or a fetch, from a part or a moment
    without a screen: ``Calls /stock/api/reserve with `product` ``.
- The caller gives the inputs of the operation, but those that the call
  itself gives, by its `Default inputs:` or its `With:`. Each side gives
  only what it has: e.g. a page the fields, the server its clock.
- The answer to a call from another part tells apart the cases of its
  operation whose outcomes differ. No answer may come, and the caller says
  what it does, under `Failure:` in `ui.md` and `outbound.md`. The
  transition may have happened or not.
- One call is three actions, each at once, on one instance: the caller
  sends, the part called runs its operation, the caller receives the
  answer. Other things happen between two of them. An algorithm that
  this makes hard has a place to be studied:
  [protocols.md](protocols.md).
- An answer may change the state of the part that receives it, by an
  operation of that part, which one of its interfaces runs.
- A message to a part with many instances says which ones it is for, from
  the state of the sender, e.g. "the phones of `booking.user`". An answer
  goes back to the instance that called.
- Work that waits inside a part, e.g. in a queue, is in its state: an
  operation adds it, and a call by the system handles it.

## What common gives

- The anonymous section of an interface of `common` holds for the document
  of the same name in every domain and at the top level:
  `common/ui.md` for each `ui.md`, `common/ui-admin.md` for each
  `ui-admin.md`.
- It gives:
  - in `ui.md`: `Rules:`, `Default outcomes:` and `Default failure:`;
  - in `api.md`: `Format:`, `Invalid:`, `Default failure:` and
    `Default answers:`;
  - in `outbound.md`: `Format:`, `Default failure:` and
    `Default delivery:`.
- `Part:` and `Default inputs:` are of their document alone: each document
  gives its own. An interface of `common` that holds only defaults has no
  `Part:`, since it may serve several parts.
- The closest default applies: what the run, the call or the send says,
  else the default of its document, else that of `common`. The rules,
  the formats and the refusals of `Invalid:` add up, those of `common`
  first.
- A domain does not repeat them. It may cite one:
  `/common/ui/general/close`.
