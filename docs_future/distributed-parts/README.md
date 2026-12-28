# Distributed parts

How a specification describes a
[distributed system](https://en.wikipedia.org/wiki/Distributed_computing):
software in several parts, each with its own data, that work together only by
messages, e.g. a page and its server. Its three problems are to be seen in the
specification, not found as bugs: each part acts on its own, they have no
common clock, and each may fail alone.

Done before 5.0.0: no release with a known fundamental gap. Gilda works on
the beta meanwhile.

This is a proposal. Decided so far: the semantics come first, in the order
model, operations, interfaces; the model says where the data of the state
is; an operation is atomic, so it reads and writes the state of one instance.
Dev43 gives the notions and the questions; each project names its own parts.
The web, its tabs and its browsers are only the examples here.

## Why

- In Gilda, most of the complexity and the bugs came from concurrency:
  between the page and the server, and between requests.
- The form of 5.0 hides it:
  - `ui.md` runs an operation of the server directly, with inputs the page
    does not have, e.g. `config` in Gilda.
  - "All the parts share one state" lets one operation change the browser
    and the database. In `03_room_booking`, deleting a session changes
    every browser that keeps it.
  - Nothing says what happens between two parts: it is implicit, spread
    over `No answer:`, `disabled while`, follow-ups and timers.

## In short

| Level | Says | Where |
|---|---|---|
| Part | the places that carry data | `common/technical.md` |
| State | the data each part carries | `model.md` |
| Operation | an atomic action on the state of one instance | `operations.md` |
| Interface | what enters and leaves one part | `ui.md`, `api.md`, `outbound.md` |
| Protocol | an analysis: how several parts reach one goal, whatever breaks | `protocols.md`, new |

Each level uses only those above it, down to what is taken as given.

Given, without a definition: a **name**, a **place**, a **value**, and **at
once**, for what nothing can see half done. The types, the domains and the
definitions of Dev43 are kept as they are.

Then, in order:

1. **Part:** a named place that carries values, its data; the name may stand for
   many places of the same kind.
2. **Instance:** one of the places that a part names: it has one, or many of the
   same kind.
3. **Message:** a value that leaves an instance and may reach another.
4. **Channel:** a way for messages from the instances of one part to those of
   another, or of the same, and what may happen to them on it.
5. **State:** the data of one instance, for one domain, with its types and
   invariants. All the instances of a part have the same types.
6. **Operation:** from inputs, a guard, a change of the state of one instance,
   and a result, at once.
7. **Interface:** for one part, the messages and the acts of people an instance
   takes, the operations they run on it, and the messages it sends.
8. **Protocol:** a goal over several instances, and the operations and messages
   that reach it.

Software in one part, of one instance, writes nothing of this: no `Part:`, no
`protocols.md`.

## 1. Parts

**A part is a named place that carries data.** Nothing else defines it: what
it does comes from the levels below.

- The project chooses its parts. A guide: two pieces of data that cannot be
  read or changed together, at once, are in two parts.
- Data is in one instance. What another has of it is a copy.
- A part has one instance or many, and says what each is for. Each instance
  carries its own data and acts on its own: it neither waits for the others
  nor knows what they do, unless a message tells it.
- Programs that work together on the same data are one part: in
  `03_room_booking`, the server and the command line share the database, and
  are one part with two interfaces, `api-http.md` and `api-cli.md`. A service
  run in ten copies on one database is one instance.
- Between two parts, or two instances, there are only messages, on a channel.
  `Channels` says which parts can talk to each other, and what may happen to a
  message on the way: a fact of the environment. Without a channel, two parts
  cannot tell each other anything: two tabs, here.

Examples of parts:

| Software | Parts |
|---|---|
| Web application | server, one; browser, one per browser; tab, one per page open |
| Mobile application, used offline | server, one; phone, one per phone |
| Service with slow work | server, one; worker, several |
| Microservices | orders, one; payments, one; stock, one: each service with its own database |
| Command line on local files | one part: nothing to write |

The web application, in `common/technical.md`:

```
## Server

Carries the accounts and the bookings.

Instances:
- one

## Browser

Carries the token of the session, shared by its tabs.

Instances:
- one per browser

## Tab

Carries what a screen shows, and what is typed in it.

Instances:
- one per page open

## Channels

- [!tab-server] Tab to Server, over HTTP, through Browser, which adds the
  token:
  - a request or its answer may be lost, or late without limit;
  - two requests may arrive in another order;
  - the library may send a request again, after a network error.
```

Classical channels, and what may happen to a message:

| Channel | Lost | Twice | Another order |
|---|---|---|---|
| UDP | yes | yes | yes |
| TCP, or a WebSocket over it | only when the connection breaks | no | no |
| HTTP, one request and its answer | when the connection breaks | if the client sends again | between two requests |
| Queue of messages, delivery at least once | no | yes | often |
| Email | yes, sometimes without notice | rarely | yes |

- Any of them may be late, without limit.
- TCP does not settle the doubt: when the connection breaks, the sender does
  not know what the other part received, nor what it did with it.
- What a library does by default counts as the channel: Datastar sends a
  request again after a network error, up to 10 times.
- A channel states only facts. What the project chooses against them is a
  behavior, in the documents of today: e.g. in `ui.md`, "[once] A request is
  sent once: only a new act of the person sends it again."
- Naming the tab and the browser apart shows cases of Gilda: a notice kept in
  the session appeared in another tab (`polish-notices`); a tab acted on an
  association renamed elsewhere (`polish-changed-identifier`). And one to
  check: Ana's tab stays open while Ben signs in from another tab, and its
  next action is Ben's.

## 2. Model: where the state is

Today a domain has one state: the first type of its `model.md`, told apart only
by its place. With several parts, it has **one state per part where it keeps
data**: `accounts` has one on the server, and one on the browser. They cannot be
one type: there is one server and many browsers.

So a state is told by its own clause, `State:`, in place of `Fields:`, as
`Entity:` tells an entity. `Part:` comes before it, when there are several
parts.

```
## Accounts

Part:
- /common/technical/server

State:
- `users: set of /accounts/model/user`
- `sessions: set of /accounts/model/session`

## Browser

Part:
- /common/technical/browser

State:
- `token: optional string`, that of the session it was given.
```

- `Fields:` is then always the type of a value: a product that is not stored by
  itself.
- `State:` is for every project, in one part too: what is stored is said, not
  deduced from the order of the sections. A state may be anywhere in the
  document; first is still best for the reader.
- A domain has at most one state per part. An operation names it as today:
  `accounts.users`, `browser.token`.
- Only a state has a place. Any other type is a value: it may be anywhere,
  and travel.
- An entity lives in the part whose state holds it. Elsewhere there is only
  its identifier, or a copy of its fields: the entity may have changed, or be
  gone.
- An invariant is about the state of one instance. What relates two parts, or
  two instances, is a guarantee of a protocol (5).
- What a screen holds, e.g. a text being typed, is also data of its part. It
  stays in the `View:` of `ui.md`: the model has only what outlives the
  screen, or follows a rule of the domain (4).

## 3. Operations: local

**An operation is an action on one instance of one part:** from inputs, a
guard, a change of the state of that instance, and a result, at once.

- It reads and writes nothing else: one that runs in a browser speaks of that
  browser, never of "every browser".
- Its part is written, under `Part:`: once at the top of `operations.md` when
  all the operations of the domain are on it, else in each operation. The
  script compares it with the state the operation uses.
- `Part:` names no instance: the operation acts on the one that runs it. How
  many there are is said by the part, in `technical.md`.
- An operation that uses no state is a computation. It says the parts that
  run it, one or several.
- What it needs from another instance is an input: a value, already old. If it
  matters that the value is still true, the guard compares it with the state,
  as `replacing` does in Gilda's `register`.
- An identifier given as input may name nothing: a case covers it.
- `now` is the clock of its instance. Two instances have no common clock: a
  time from another is an input like any other.
- Its result is a copy, true at the moment of the transition.
- A refinement, or an operation run by an effect, is on the same part and
  the same instance.

At once is what the specification says; the code has to make it true, and
`technical.md` says how, e.g. one transaction each. In Gilda, `names-race-lock` and
`session-stale-save` were code that did not.

Log out, in `03_room_booking`:

```
## Log out

Part:
- /common/technical/server

Inputs:
- `session: optional /accounts/model/session`
- `now: /time/model/instant`

Cases:
1. [unauthenticated] When not `signed-in(session, now)`.
2. [ended] Otherwise:
   - Effect: `session` is deleted.
```

The browsers that keep its token are not changed: they cannot be. Their token
names nothing any more, and their next call is `unauthenticated`.

## 4. Interfaces: the borders

**An interface is the border of one part:** the messages and the acts of people
an instance takes, the operations they run on it, and the messages it sends. It
runs only the operations of its own part, on that instance.

- `ui.md` holds more than a border: the data of the screen, under `View:`, and
  the actions on it, its events and their outcomes. Both belong to the instance
  that shows the screen. `model.md` and `operations.md` keep what outlives the
  screen, or follows a rule of the domain.
- To use another part, an interface sends a call to the `api.md` of that part. In
  `ui.md`, an event `calls /api-http/book` where it ran the operation.
- A message to a part with many instances says which it is for, e.g. "the
  phones of `booking.user`". The sender must know them: what it needs for that
  is in its own state. An answer goes back to the instance that asked.
- Each part gives only what it has: e.g. a tab the fields, the browser the
  token, the server the configuration and `now`.
- The `api.md` of a part lists every call it accepts.
- An event that calls has an outcome for each answer the call may give: the
  cases of the operation, the refusals of `Invalid:`, and `No answer:`.
- An answer may change the state of the part that receives it, e.g. the token
  after Log in. The interface says it, as an operation of that part.

One call is three actions, not one. Each happens at once, on one instance, e.g.
when Ana books a slot:

1. The sender sends the request: Ana's tab, at her click. It now waits, and the
   server knows nothing yet.
2. The receiver runs its operation: the server books the slot. It is booked,
   and the tab does not know it yet.
3. The sender receives the answer: the tab closes the dialog. Both agree.

Time passes between two of them, and other things happen:

- Between 1 and 2, Ben may book the same slot, so Ana's request is refused; or
  the request is lost, and nothing is booked.
- Between 2 and 3, the answer may be lost, or Ana may close her tab: the slot
  is booked all the same.

A lost request and a lost answer look the same to the sender: no answer. So it
cannot say "it failed", only "I do not know".

`Runs on:` goes: `Part:` in `operations.md` replaces it.

## 5. Protocols: the distributed algorithm

Today, no document says how the parts work together. This is the hard part,
and the new one.

**A protocol is a joint action, and how it is carried out.** The joint action
is the goal, over several parts, as if it happened at once. No network can do
that, so the protocol gives the local actions and the messages that reach it,
what may go wrong between them, and what is guaranteed anyway.

```
## <Protocol>

<What it is for.>

Parts:
- <part>

Goal:
- <The change of the parts, as if at once.>

Steps:
1. <part>: <event, call or operation, by its path>.

Breaks:
- [<tag>] <What happens between two steps>: <what follows>.

Guarantees:
- [<tag>] Always: <what holds at every moment>.
- [<tag>] In the end: <what holds once the messages get through>.
```

### Meaning

- The whole is the data of every instance of every part, and the messages on
  their way. Nobody can read it: only the specification speaks of it.
- One thing happens at a time: a part takes a message or an event from
  outside, makes one action, and sends messages; or a channel loses a message.
- `Always:` holds in every whole that can be reached, whatever is lost, late
  or crossed.
- `In the end:` holds after a time without loss, when nothing new starts.

### Questions each protocol answers

`Breaks:` goes through the same list; one that cannot happen says why.

| Break | Question |
|---|---|
| old copy | the state changed since the sender read it |
| lost request | nothing happened, and the sender does not know |
| lost answer | it happened, and the sender does not know |
| twice | a person or a library sends it again: what stops it, and does the operation, run a second time, answer something true? |
| crossed | two requests of one sender arrive, or are answered, in another order |
| stopped | a part stops between two steps, e.g. a tab closed, a server restarted |

### Routine protocols

Most calls follow one of a few shapes. The project writes each shape it needs
once, and each call names the one it follows, so nothing is implied:
`calls /api-http/show-day as /common/protocols/load`. Dev43 offers two as
patterns:

- **Load:** a part takes a copy from another. An answer to an older request
  than the one held is dropped. Without an answer, it keeps its copy and
  tells that it may be old.
- **Change:** a part asks another for a change. It sends one at a time, and
  each once. Without an answer, it does not know: it says so, and loads again
  before a new try.

A shape adds no behavior either: these rules are written in `ui.md`, once for
many screens, and the shape cites them, e.g. `[once]` for the break [twice].

A Change is not enough by itself: a request only late may arrive after the
load, and be followed by a second one. So its operation must also answer
something true when run a second time.

Only a protocol with something of its own gets a section: several calls, an
email in the middle, a timer, a conflict between users. In Gilda: sign-in by
code, replacing a registration, the shared link.

### Example: Book a slot

```
## Book a slot

Parts:
- /common/technical/tab
- /common/technical/server

Goal:
- The server holds a new booking of the slot, and the tab shows it.

Steps:
1. Tab: /ui/page-day/slot-click, on its copy of the day.
2. Tab: /ui/dialog-booking/book-click sends /api-http/book.
3. Server: /bookings/operations/book.
4. Tab: /ui/dialog-booking/book-click/booked closes the dialog.
5. Tab: /ui/page-day/show loads the day again.

Breaks:
- [old-copy] Another books the slot between 1 and 3: `taken`, and nothing
  is booked.
- [lost-request] Between 2 and 3: nothing is booked.
- [lost-answer] Between 3 and 4: the slot is booked, and the tab cannot tell
  it from [lost-request]. /ui/dialog-booking/book-click/lost says so, and
  /ui/page-day/show loads the day again.
- [twice] The library sends nothing again: /ui/general/once. When the person
  does, the second request finds the booking of the first:
  /bookings/operations/book/held, and the dialog closes.
- [crossed] ./book is disabled while a call waits.
- [stopped] The tab closes: the slot is booked or not, never in part. The
  server stops: as [lost-request] before 3, as [lost-answer] after.

Guarantees:
- [once] Always: one click makes at most one booking.
- [true] In the end: a tab showing that day shows the booking if and only if
  the server holds it.
```

Writing it shows a flaw of today's example. After a lost answer, the dialog
says "The booking cannot be saved now. Try again."; it was saved. The user
tries again and reads "This slot was just booked. Choose another.": by
themselves. Nothing in the present form leads the writer to see it. The fix, in
the documents of today:

- `operations.md`, in Book, before [taken]: "[held] When a booking of the room
  has the user of `visitor.session`, `start` and `end`: Result: `booking`, that
  booking." Nothing changes, and its title stays that of the first try.
- `ui.md`: [held] closes the dialog, as [booked]; [lost] shows "No answer from
  the server. Try again.", a new try being safe with [held]; and `show` of the
  day runs also on [lost].
- `ui.md`, in the general rules: `[once]`, which the example does not have.

### A case to write: a failed send on screen

A person asks for a code by email, and the email cannot be sent. The screen
should say "We couldn't send the code.", but the server has answered already:
the send comes after the operation, and its failure later still. Nothing in the
present form can bring it to the screen. A protocol chooses how:

- **Ask again:** the failure is written in the state of the server, by an
  operation; the tab loads it, e.g. every 5 seconds while it waits.
- **Wait:** the server answers only once the email is accepted or refused. The
  person waits longer, and the answer may be lost as any other.
- **Say it beforehand:** "If no email comes, ask for another code." Nothing is
  sent back.

None tells that the email arrived: accepted by the relay is all the server
knows. Gilda's sign-in by code is the case to try.

### An analysis, as `security.md`

`security.md` goes from each threat to the statement that stops it. In the same
way, `protocols.md` goes from each break to the statement that handles it.

- It adds no behavior. A break that nothing handles is a hole: it is fixed in
  the operations or the interfaces, by a new case or outcome, which the
  protocol then cites.
- It alone states the goal and the guarantees: no single part can promise them.
- As for a threat, the human may accept a break instead: `Accepted: <what
  happens, and why it is fine>`.
- The other documents do not cite it, but for `security.md`: a guarantee may
  mitigate a threat, e.g. "a code works only once".
- The script reports the protocols that a change touches, by their steps, and
  the soundness check goes through them again.

Found this way in Gilda, by reading: a volunteer signs up for a slot and the
answer is lost. They try again, and `register` answers `taken`, since the slot
is held, by themselves: "Someone took this slot in the meantime." The fix is a
case of `register`, the slot already held by the member, and its outcome.

### Where they live

- The shapes: `common/protocols.md`. A shape cites no screen and no call, so
  every domain may use it.
- A protocol of its own: `protocols.md` of the domain that may cite all its
  steps, e.g. `core` for Gilda's sign-in by code; else at the top level, e.g.
  Book a slot, or an order both paid and in stock.
- An interface names only a shape. A protocol of its own cites the events, the
  calls and the operations of its steps, and none cites it back. It is built on
  the shapes: Book a slot is a Change, then a Load, and what is particular to
  it.

### Beside the other documents

- `scenarios.md` tells one run, as an example. A protocol speaks of all runs.
- `outbound.md` stays the border with outside services; a protocol may have an
  email among its steps.
- A break or a guarantee has a tag, so a test cites it: the end-to-end level
  can cut a request or its answer. One no test can reach has `!`.

## Performance: the load

Today `performance.md` leaves out the load: requests come one at a time. With
many tabs, requests overlap; and since each operation is at once, those of the
server may have to wait for each other, e.g. for a lock. To study:

- the load is said with the limits: how many instances, sending how often, e.g.
  "50 tabs, each loading the day every 60 seconds";
- a limit holds under that load, and a test level can produce it;
- a small project leaves it out, and says so;
- a run of `ui.md` is no longer timed on its own: it always goes through a call
  of `api.md`.

## What is checked

By `check.py`:

- each state has a `Part:`, when there are several parts, and a domain has at
  most one state per part;
- each operation has its `Part:`, and names only the state of that part, as
  far as the script can tell;
- an interface runs only operations of its part, and calls only others;
- each event has an outcome for every answer of its call, and names
  the shape the call follows;
- each step of a protocol cites something of the part it names.

By the soundness check:

- no operation speaks of the data of another instance, of its part or not;
- each protocol answers the six breaks, by a statement cited or `Accepted:`;
- each guarantee follows from the steps, the breaks and the facts of the
  channels.

## Theory

The model comes first in Dev43, so the theories that place the data first
fit; those that define a process by its steps (Lamport) do not.

- **Joint actions** (Back, Kurki-Suonio, 1987), the base of distributed
  action systems: "processes are passive carriers of their local data",
  and "all data are assumed to be local to some process". An action is a
  guard and a finite operation on the data of the processes it needs; "a
  private action by a single process is a special case". A concurrent run
  is always equivalent to a sequential one.
  [Paper](https://static.aminer.org/pdf/PDF/000/267/271/serializability_in_distributed_systems_with_handshaking.pdf)
- **Located types**: the type says where the data is. `a @ l` is an `a` at
  `l` in [HasChor](https://arxiv.org/pdf/2303.00924); `on` in
  [ScalaLoci](https://decomposition.al/CSE290S-2023-01/readings/scalaloci.pdf),
  which also says how many of each kind of place are linked: a client to
  one server, a server to many clients.
- **Distributed abstract state machines** (Gurevich): one global state, of
  which each agent sees its own view; `Self` tells one agent of a kind
  from the others.
  [Guide](https://arxiv.org/pdf/1808.06255)
- **Invariant confluence** (Bailis et al.): which invariants hold over
  several copies without coordination, and which cannot.
  [Paper](https://arxiv.org/pdf/1402.2237)

An operation of Dev43 would be a private action: one place only. A joint
action over two places needs both at once, which a network cannot give.

## Cases from Gilda

To go through, to test the proposal. The last column is what I expect, not yet
checked, except where it says "checked".

| Problem | Commits | Seen by |
|---|---|---|
| Two requests at once break an invariant | `names-race-lock` | 3, atomic |
| A request writes back an old copy, undoing a sign-out | `session-stale-save` | 3, atomic |
| The page shows a state changed since | `taken-menu-past-failed` | 5, old copy |
| The page leaves before the answer: is the change kept? | `e2e-connection-leak`, `whole-answers` | 5, stopped |
| A request sent again by the library runs twice | `datastar-retry-*` | checked: 1, channels; 5, twice |
| The answer is lost, the person tries again, and reads that someone else took the slot | none: found by reading | checked: 5, lost answer and twice |
| A notice shows in another tab | `polish-notices` | 1, parts |
| A tab acts on something renamed elsewhere | `polish-changed-identifier` | 5, old copy |
| A message of an earlier try stays on screen | `menu-message-cleared`, `failed-cleared-on-close` | nothing: inside one tab |

### Sent again, and the lost answer

- Channel: "the library may send a request again, after a network error". The
  writer has to look up what the library does by default.
- [twice], by the library: `[once]` of `docs/common/ui.md`, already written.
- [lost-answer]: `show` of the occurrence menu runs also on
  `./register-click/failed`. The person sees their registration, and "Sign up"
  is gone.
- [twice], by the person: a new case of `register`, before [taken]: "[held]
  When the registration of the slot, not `cancelled`, has `member`." No effect;
  the menu loads again, without a message. In the dialog that replaces a
  registration, it closes the dialog, and the menu loads again.
- [held] also covers an old copy: a manager proposes the slot to a volunteer
  whose menu is open; they click "Sign up", and read that someone took it.

The form leads to both. The fix is an increment of Gilda, not made here.

## Cost

- Gilda: about 44 operations run by its pages, each a call to add to
  `api.md`; a name of protocol on each event; the routine protocols; a few of
  its own.
- Every project in several parts migrates. Those in one part only change
  `Fields:` to `State:` in the state of each domain, which a script can do.

## Next

1. Go through the cases of Gilda, one at a time, with the human. Gilda is in
   `/home/joris/DEV/perso/gilda`: read it, never change it. For each line of
   the table:
   - read its commits: `git log --all --grep='\[<name>'`;
   - write here, in short, the statements of the new form that cover it;
   - check that writing them leads to the problem without knowing it before;
     if not, change the form, or say that it does not cover the case;
   - correct the last column of the table.

   Done: a request sent again, and the lost answer. Next: two requests at once
   that break an invariant, `names-race-lock`.
2. Try it on paper on one screen of Gilda, the occurrence menu, with its
   protocol.
3. Try it on software without a web page, e.g. two services, each with
   its database, where an order must be both paid and in stock: a small new
   example, since `04_shipping` becomes one part.
4. Carry it to the docs, the skills, `check.py` and the examples; and to
   `process_principles.md`, which says today that the model and the operations
   hold whatever the parts.
   In `03_room_booking`, the dialog disables ./book while a call waits.

Left for later: how `api.md` answers with HTML without restating `ui.md`.
