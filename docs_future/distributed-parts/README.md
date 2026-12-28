# Distributed parts

How a specification describes a
[distributed system](https://en.wikipedia.org/wiki/Distributed_computing):
software in several parts, each with its own data, that work together only by
messages, e.g. a page and its server. Each part acts on its own, they have no
common clock, and each may fail alone.

Dev43 does not solve these problems in general: finding and solving them is
the project's work. It makes them possible to write down and to study.

Done before 5.0.0: no release with a known fundamental gap. Gilda works on
the beta meanwhile.

This is a proposal. Decided so far: the semantics come first, in the order
model, operations, interfaces; the model says where the data of the state
is; an operation is atomic, so it reads and writes the state of one instance.
Dev43 gives the notions and the places; each project names its own parts, and
chooses what it studies.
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
| Protocol | a study of an algorithm, where the project finds it worth it | `protocols.md`, new, optional |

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
8. **Protocol:** a goal over actions that may cross or fail, on several
   instances or on one, and how it is still reached.

Software in one part, of one instance, has no `Part:`.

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

- `Channels` states facts, what a library does by default included. What the
  project chooses against them is a behavior, in the documents of today: e.g.
  in `ui.md`, "[once] A request is sent once: only a new act of the person
  sends it again."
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
  two instances, can be the goal of a protocol (5).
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

At once is what the specification says; the code has to make it true. Where
that is hard, a protocol can study it (5). In Gilda, `names-race-lock` and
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

## 5. Protocols: a place to study an algorithm

Today, no document has a place for how several actions work together, when they
may cross or fail: between parts, or between two requests on one server.

`protocols.md` is that place. It is optional: the project writes a protocol
when it finds a problem worth studying.

```
## <Protocol>

<What it is for.>

Goal:
- <What is to hold, or to happen.>

How:
- <The steps, or the technique, citing the operations, events and calls.>

Breaks:
- <What may go wrong>: <what follows>.
- [<tag>] <The same, for one that a test checks.>
```

- It adds no behavior: what a person or a caller can see is in the operations
  and the interfaces, and the protocol cites it. How the code reaches the goal,
  e.g. a wait, is in the protocol itself.
- `Breaks:` holds those the project chose to study. One may be accepted:
  `Accepted: <what happens, and why it is fine>`.
- A tag on a break is optional: the project gives one to a break it wants
  tested, and a test then cites it. Without a tag, it is only studied.
- It is in the domain that may cite all it needs, else at the top level.
- `security.md` may cite one, e.g. "a code works only once".
- `scenarios.md` tells one run, as an example. A protocol speaks of all runs.

### Advice: what may go wrong

Examples to think with, not a list to go through:

- The state changed since the sender read it.
- A request is lost, or its answer: the sender cannot tell which.
- A request is sent twice, by a person or a library.
- Two requests arrive, or are answered, in another order.
- A part stops halfway, e.g. a tab closed, a server restarted.
- Two runs read the same state before either writes.

What a channel may do to a message, for some of them:

| Channel | Lost | Twice | Another order |
|---|---|---|---|
| TCP, or a WebSocket over it | only when the connection breaks | no | no |
| HTTP, one request and its answer | when the connection breaks | if the client sends again | between two requests |
| Queue of messages, delivery at least once | no | yes | often |
| Email | yes, sometimes without notice | rarely | yes |

Any of them may be late, without limit.

### Example: Book a slot

```
## Book a slot

Goal:
- The server holds a new booking of the slot, and the tab shows it.

How:
- /ui/dialog-booking/book-click calls /api-http/book, which runs
  /bookings/operations/book; then the dialog closes, and
  /ui/page-day/show loads the day again.

Breaks:
- [lost-answer] The slot is booked, and the tab cannot know it.
  /ui/dialog-booking/book-click/lost asks for a new try, and the day loads
  again.
- [twice] The new try finds the booking of the first:
  /bookings/operations/book/held, and the dialog closes.
```

Studying it shows a flaw of today's example. After a lost answer, the dialog
says "The booking cannot be saved now. Try again."; it was saved. The user
tries again and reads "This slot was just booked. Choose another.": by
themselves. The fix, in the documents of today:

- `operations.md`, in Book, before [taken]: "[held] When a booking of the room
  has the user of `visitor.session`, `start` and `end`: Result: `booking`, that
  booking." Nothing changes, and its title stays that of the first try.
- `ui.md`: [held] closes the dialog, as [booked]; [lost] shows "No answer from
  the server. Try again.", a new try being safe with [held]; and `show` of the
  day runs also on [lost].

### Example: Keep names distinct

On one part, from Gilda, in `core/protocols.md`:

```
## Keep names distinct

Goal:
- /core/model/membership/distinct-names holds when several requests give
  names at the same time.

How:
- /core/operations/add-member, /core/operations/set-local-name and
  /core/operations/change-display-name each wait for the others on the same
  association or the same user, before they read.

Breaks:
- [both-read] Two requests read the members before either writes: the wait
  prevents it.
```

### A case to write: a failed send on screen

A person asks for a code by email, and the email cannot be sent. The screen
should say "We couldn't send the code.", but the server has answered already:
the send comes after the operation, and its failure later still. Nothing in the
present form can bring it to the screen. A protocol is the place to choose how:

- **Ask again:** the failure is written in the state of the server, by an
  operation; the tab loads it, e.g. every 5 seconds while it waits.
- **Wait:** the server answers only once the email is accepted or refused. The
  person waits longer, and the answer may be lost as any other.
- **Say it beforehand:** "If no email comes, ask for another code." Nothing is
  sent back.

None tells that the email arrived: accepted by the relay is all the server
knows. Gilda's sign-in by code is the case to try.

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
- each event has an outcome for every answer of its call;
- the paths a protocol cites resolve, as in any document.

By the soundness check:

- no operation speaks of the data of another instance, of its part or not.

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

Is there a place to write each problem, and its solution? Yes for all, from
their commits.

| Problem | Commits | Place |
|---|---|---|
| Two requests at once break an invariant | `names-race-lock` | `protocols.md`: Keep names distinct |
| A request writes back an old copy, undoing a sign-out | `session-stale-save` | `operations.md`: Sign out is at once; `protocols.md` for how the code stores a session |
| The menu loads again after "taken", and the day is past or the load fails | `taken-menu-past-failed` | `ui.md`: the outcomes of the call |
| The page leaves before the answer: is the change kept? | `e2e-connection-leak`, `whole-answers` | `operations.md`: the operation is at once, whoever waits; `protocols.md` for how the code ensures it |
| A request sent again by the library runs twice | `datastar-retry-*` | `Channels` for the fact, `ui.md` for the choice |
| The answer is lost, the person tries again, and reads that someone else took the slot | none: found by reading | `operations.md` and `ui.md`: a case [held] of `register`; `protocols.md` for the study |
| A notice shows in another tab | `polish-notices` | the data of the part Tab |
| A tab acts on something renamed elsewhere | `polish-changed-identifier` | `api.md`: the call gives the identity of the association, not its name in the URL |
| A message of an earlier try stays on screen | `menu-message-cleared`, `failed-cleared-on-close` | `ui.md`: inside one tab |

Two are still open in Gilda, each for an increment of its own there:

- The lost answer: `register` gets a case [held], when `member` already has
  the slot, with no effect, and the menu loads again; `show` of the menu also
  runs after `./register-click/failed`.
- The locks on names are only in the code, since the migration to 5.0 dropped
  the rule `[one-at-a-time]`: the protocol above would hold them.

## Cost

- Gilda: about 44 operations run by its pages, each a call to add to
  `api.md`; and the protocols it chooses to write.
- Every project in several parts migrates. Those in one part only change
  `Fields:` to `State:` in the state of each domain, which a script can do.

## Next

1. Try it on paper on one screen of Gilda, the occurrence menu. Gilda is in
   `/home/joris/DEV/perso/gilda`: read it, never change it.
2. Try it on software without a web page, e.g. two services, each with
   its database, where an order must be both paid and in stock: a small new
   example, since `04_shipping` becomes one part.
3. Carry it to the docs, the skills, `check.py` and the examples; and to
   `process_principles.md`, which says today that the model and the operations
   hold whatever the parts.
   In `03_room_booking`, the dialog disables ./book while a call waits.

Left for later: how `api.md` answers with HTML without restating `ui.md`.
