# Interfaces

An interface is the border of one [part](technical.md#parts), or of the
whole software when it has one part: the messages and the acts of people it
takes, the operations they run, and the messages it sends.

There are three kinds, and here is what they share:

- [ui.md](ui.md): the screens, for a person;
- [api.md](api.md): the calls the part receives, and its answers;
- [outbound.md](outbound.md): the calls it makes. A **send** follows a
  case of an operation; a **fetch** comes before an operation, and gives it an
  input.

The model and the operations say what may happen, the interfaces what does.
So a rule on the state is in an operation, and holds however it is called.

## Syntax

### Names

- Each document of an interface is one interface. Several of a kind in one
  domain each have a name of their own, after the kind: `api-public.md` and
  `api-worker.md`, or `_ui-admin/`. The title and the paths follow:
  `# Board: api-worker`, `/api-worker/create-task`.
- The name is the interface's, not the part's: one part may have two.
- Calls of different natures are different interfaces, also in software
  in one part: HTTP and a command line are `api-http.md` and
  `api-cli.md`, each with its own `Format:` and `Invalid:`.

### Anonymous section

- When the software has several parts, it names first the one the interface is
  of: `Part:`, then `- /common/technical/server`.
- A clause that a run, a call or a send may replace with its own has a name
  starting with `Default`:
  - the source of the inputs: `Default inputs:`, in `ui.md` and `api.md`;
  - the answers to a case: `Default outcomes:` in `ui.md`, `Default answers:`
    in `api.md`;
  - a failure, or no answer: `Default failure:`, in all three;
  - a send not finished: `Default delivery:`, in `outbound.md`.
- The others always hold, and add up with what a section says: `Rules:`,
  `Format:` and `Invalid:`.

### Answers

What runs an operation, or calls one of another part, answers its cases:

- one tag per case, naming it. What is not a case, e.g. no answer in `ui.md`,
  has a clause of its own;
- cases with the same answer share its line, in any order,
  `- [member], [other]`, each keeping its own path;
- the line of an `unspecified` case says `Unspecified.`

### Grammar

What several interfaces use, in the notation of
[README.md](README.md#grammar); `part-path` is the one of
[technical.md](technical.md#grammar).

```
part        ::= "Part:"        "- " part-path
default-inputs
            ::= "Default inputs:"
                               { "- `" <input> "`: " <source> }

fetch       ::= "from " outbound-path
                [ " with `" <value> "`" { ", `" <value> "`" } ]
call-path   ::= [ "/" <domain> ] "/api" [ "-" <interface> ]
                "/" <section>
outbound-path
            ::= [ "/" <domain> ] "/outbound" [ "-" <interface> ]
                "/" <section>
```

## Well-formedness

The conditions on every document are in
[README.md](README.md#well-formedness); here are those of every interface.

`/specification/documents` also requires:

- In a domain, several interfaces of a kind each have a name of their own.

### [interfaces]

- A refinement is cited by the path of the operation it refines.
- An interface runs only operations of its part, and calls only an `api.md` of
  another part.
- A clause whose name starts with `Default` is only in an anonymous section,
  which has no clause of the same name without `Default`.
- What replaces a default is not the same text.
- In `ui.md` and `api.md`, each case of the operation run or called has its
  line, unless a default of the document or of `common` answers it, and no line
  has another tag.

### [reach]

A notice: it does not make the script fail.

- It lists the operations that no `ui.md` or `api.md` runs, no `Effect:`
  runs and no operation refines. A refinement is not listed: it runs with
  the operation it refines. Such an operation is allowed.
- It lists the calls without `Call:` nor `Trigger:` that no part makes.
- It lists nothing in a project with no `ui.md` and no `api.md`.

## Semantics

### Running an operation

- An interface gives every input of the operation it runs, the caller
  included, e.g. `session`, and `now` when the operation takes it.
- It maps what it receives to inputs by type alone, e.g. a language
  kept by the browser that is not a `/model/language` is read as no
  `language`.
- **A value not of its input's type** reaches no operation: the interface
  says what it answers.
- **A call that no guard of its operation accepts** has no
  [transition](operations.md#transitions) either: the interface says what it
  answers, under `Invalid:`, by a condition that reads only the values of the
  inputs, e.g. "When `b` is 0". The guard still protects the state: the
  condition only gives the answer.
- **An input from a fetch** is asked once the other inputs are checked, their
  types and the conditions of `Invalid:`. A failed fetch reaches no operation:
  the interface says what it answers, under `Failure:`.
- **A page may be unable to check** a value it sends to another part, e.g. the
  content of a file. The `Invalid:` of the `api.md` refuses it, and the page
  answers the refusal under its own `Failure:`, as it does a failed fetch of
  the `api.md`.
- Serving a static page or asset runs no operation.

### Between parts

- Between two parts, or two instances of one, there are only messages, on
  one of the [channels](technical.md#channels). The `api.md` of a part lists
  every call it accepts, those of the other parts included. It is called:
  - by an event of `ui.md`: `calls /api-http/book`;
  - by a send or a fetch of `outbound.md`, from a part or a moment
    without a screen: ``Calls /stock/api/reserve with `product` ``.
- Programs that share the data of a part are interfaces of that part, e.g.
  a server and a command line on one database.
- The caller gives the inputs of the operation, but those that the call
  itself gives, by its `Default inputs:` or its `With:`. Each side gives
  only what it has: e.g. a page the fields, the server its clock.
- One call is three actions, each at once, on one instance: the caller
  sends, the part called runs its operation, the caller receives the
  answer. Other things happen between two of them. A
  [protocol](protocols.md) can study an algorithm that this makes hard.
- No answer may come: the transition may have happened or not. The caller says
  what it does, under `Failure:`.
- An answer may change the state of the part that receives it, by an
  operation of that part, which one of its interfaces runs.
- A message to a part with many instances says which ones it is for, from
  the state of the sender, e.g. "the phones of `booking.user`". An answer
  goes back to the instance that called.
- Work that waits inside a part, e.g. in a queue, is in its state: an
  operation adds it, and a call by the system handles it.

### What common gives

- The anonymous section of an interface holds for its document alone. That of
  an interface of `common` holds for the document of the same name in every
  domain and at the top level: `common/ui.md` for each `ui.md`,
  `common/ui-admin.md` for each `ui-admin.md`.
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

### Obligations

- [refused] Every call outside all the guards of its operation meets a
  condition of `Invalid:`, and no call that a guard accepts does. This
  condition reads no state, no field of an entity, and no input a fetch gives:
  a refusal that depends on these is a case of the operation. For a value a
  page cannot check, the condition is in the `api.md` it calls.
- [parts] The caller has what it gives: each source is data of its own part,
  e.g. a page has neither the session nor the clock of the server. Each call
  goes over a channel, and each call that something can make to a part is in
  an `api.md` of that part.
- [again] After no answer, the same call made again finds the change of the
  first: the case it meets tells the caller something true, e.g. `[held]`,
  not `[taken]`.
- The answer to a call from another part tells apart the cases of its
  operation whose outcomes differ.
- Each value and each condition meets `/specification/well-defined`. An answer
  or a send reads the state after its operation, where a deleted entity has no
  field: the operation returns what is needed of it.

### What a test establishes

- An answer: from a state and inputs that select its case, what is answered,
  or shown. That the case is right is for the tests of the operation.
- A default: once, since it does the same wherever it applies. What replaces
  it has its own test.
- A failure: the answer lost once the operation has run, or the fetch failed.

## Advice

- The project chooses where an interface lives: one document per domain when
  its domains have screens or calls of their own, or one at the top level.
- What holds for every domain is in `common`, and is not repeated. A domain
  may cite it: `/common/ui/general/close`.
- A default suits a guard several operations share, e.g. `[unauthenticated]`.
- A definition of `model.md`, called by a guard and by the condition of
  `Invalid:` that answers for it, keeps them alike.
- An interface does not restate what the model and the operations
  say, e.g. that a chosen value stays until changed.
