# Distributed parts

How a specification describes a
[distributed system](https://en.wikipedia.org/wiki/Distributed_computing):
software in several parts, each with its own data, that work together only by
messages, e.g. a page and its server. Each part acts on its own, they have no
common clock, and each may fail alone.

Dev43 does not solve these problems in general: finding and solving them is
the project's work. It makes them possible to write down and to study.

Released in 5.0.0; the example of a
[failed send on screen](#a-failed-send-on-screen) came after.

The form is described in [docs/specification/](../../docs/specification/README.md):
the parts and the channels in `technical.md`, the states in `model.md`, then
`operations.md`, the interfaces, `protocols.md` and the load in
`performance.md`. This folder keeps the reasons, the trials and what is left.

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

## A failed send on screen

An email fails after the server has answered the page. The form can bring it
to the screen: the `Failure:` of the send triggers a call of `api.md`, whose
operation records it, and the page loads it. Written in
[03_room_booking](../../docs/examples/03_room_booking/docs/protocols.md),
"Report a failed email".

- **Wait**, answering the page only once the email is accepted or refused, has
  no place in the form: a send comes after its operation.
- **Say it beforehand**, "Nothing received? Send a new code.", needs no
  protocol. It suits Gilda: its local `sendmail` normally queues an email at
  once, so the server rarely learns of a failure.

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

## Trial: the occurrence menu of Gilda

On paper. Every event fits. It showed, in Gilda, for increments of its own:

- **Who acts:** `member` comes from "the user signed in in this browser", which
  a tab cannot know. When Ben signs in from another tab, "Sign up" in Ana's
  registers Ben; "Take over" sends Ana's id under Ben's session.
- **The lost answer:** `register` gets a case [held], when `member` already has
  the slot, and the menu loads again; `show` of the menu also runs after
  `./register-click/failed`. The same for Confirm and Cancel: today each new
  try falls in [other], "Something went wrong. Try again.", though it is done.
- **Two clocks:** `new-day` compares the `today` of the tab with that of the
  server: a wrong clock loads the schedule every minute. Read in the
  specification, not checked in the code.
- **What the tab lacks:** `get-schedule` returns `today` and the viewer.
- The locks on names are only in the code, since the migration to 5.0 dropped
  the rule `[one-at-a-time]`: the protocol "Keep names distinct" would hold
  them.

And in the form: a call that only the pages make needs neither route nor
answers in `api.md`, about 4 lines each.

## Trial: three services

An order both paid and in stock, now
[05_canteen](../../docs/examples/05_canteen/docs/README.md). It showed that a
part without a screen had no place to call another: `outbound.md` does it.

## Cost

- Gilda: about 44 operations run by its pages, each a call to add to
  `api.md`; and the protocols it chooses to write.
- Every project in several parts migrates. Those in one part only change
  `Fields:` to `State:` in the state of each domain, which one command does.

## Next

1. Done: `docs/specification/`, `process_principles.md` and the examples.
2. Done: the skills, `check.py` with its tests, and the step To 5.0 of
   `dev43:migrate`.

3. Done: a page rendered by its server, as in Gilda: its answers come with it,
   and `api.md` leaves the format of its calls free, so it does not restate
   `ui.md`.

Done: Gilda is migrated, on 2026-12-29, in three patches, one per domain. No
subject lacked a place. Its `docs/` grew by 13%.

Done: the [failed send on screen](#a-failed-send-on-screen).

Left: Gilda and tool-lending have no `protocols.md`. Candidates, for them to
choose:

- Gilda: keep names distinct, and at most 5 codes an hour, both held by locks
  that only the code states; keep a manager, when two demote each other
  (suspected bug).
- tool-lending: registering a member again after a lost answer.
