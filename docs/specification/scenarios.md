# scenarios.md

The journeys through the software, each from a starting moment, step by
step. Each is one end-to-end test, and the human tries the software
by them.

A scenario adds no rule: what it shows follows from the model, the
operations and the interfaces. A thing shown that no statement gives is a
missing statement, added to its document.

The [grammar](#grammar) gives the form, the [semantics](#semantics) what a
scenario claims and what it leaves unsaid.

## Skeleton

```
# <domain>: scenarios

## <Scenario>

Plays:
- <path of a threat>

Start:
- <A fact of the state, or the page someone has open.>

Steps:
1. <An action through an interface, or what its actor then gets
   back.>
```

## Sections

- One section per scenario, named after it.
- `Plays:` comes first in an abuse scenario only: the paths of the
  threats it plays, one per item.
- Then `Start:`, the starting moment, one fact per item; without it, any
  moment suits.
- Then `Steps:`, a numbered list.
- No tags: neither the scenario nor its steps.

## Start

`Start:` holds one moment, with two kinds of facts:

- the state, and the time when it matters: `Ana holds Atlas tomorrow from
  10:00 to 11:00.`
- the page someone has open, as it is when just shown: `Ben is on the grid
  of tomorrow.` Without it, no page is open.

What depends on an order is in `Steps:`, e.g. a page opened before a change
it does not show.

## Steps

- A step is an action through an interface, or what the actor then
  gets back, or both:
  - an action: a trigger of `ui.md`, or a call of `api.md`, e.g. a
    command, a cron job, a webhook;
  - what comes back: a display, an answer, or a send of
    `outbound.md`, e.g. the email the user receives.
- Each action says who does it: a first name when several people act,
  "the user" when there is one. Something outside the software may act
  too: `The nightly job runs.` `Start:` says what sets each apart, when it
  matters: `Ana is signed in.`
- In plain words; an exact value only when it is the point of the
  step.

## Abuse scenarios

- The attacker is an actor of `security.md`, given in `Start:` by the name
  it has there: `Mallory, Staff, is signed in.` Each threat under `Plays:`
  is about this actor.
- Its steps are requests across the boundary of the threat, beyond
  what the UI offers when the attack needs it, e.g. a forged request.
- It ends on what stops the attack, then on the asset left intact, when
  that can be seen.
- A threat with only `Accepted:` has no scenario: nothing stops it.

A web application where associations share a schedule, with the
threats of `security.md`:

```
# Schedule: scenarios

## First booking

Start:
- Ann is a member of the association Riverside.
- She is signed out, on the sign-in page.

Steps:
1. Ann asks for a sign-in code for her email.
2. She receives an email with the code.
3. She types the code: the schedule of Riverside opens.
4. She books a free slot.
5. The slot shows her name.

## Session guess

Plays:
- /security/public/guess

Start:
- Ann, a member of the association Riverside, is signed in.
- Eve, Attacker, is not signed in.

Steps:
1. Eve calls the schedule of Riverside with random session ids.
2. Each call answers the sign-in page.
```

## Grammar

The notation is the one of [README.md](README.md#grammar). In
`_scenarios/`, each section is a file, its title in place of the heading.

```
document    ::= { scenario }
scenario    ::= "## " <name> [ plays ] [ start ] steps

plays       ::= "Plays:"       "- " threat-path { "- " threat-path }
start       ::= "Start:"       { "- " <a fact> "." }
steps       ::= "Steps:"       step { step }
step        ::= <n> ". " ( <action> [ ": " <what comes back> ]
                         | <what comes back> ) "."

threat-path ::= [ "/" <domain> ] "/security/" <boundary> "/" <tag>
```

- A `threat-path` is one of a threat tagged without `!`, which has
  `Mitigated:`.

## Semantics

### One possible run

From `Start:`, with these actions, in this order and nothing else, the
actors get what the steps say.

- **Complete:** a step is over once all it causes is done: the answers of
  its runs, their follow-ups, its sends.
- **Time:** it moves only as much as a step says, e.g. `Within a minute,
  Ben's grid shows Atlas free.` Until then, nothing timed occurs, neither
  an `every <duration>` of `ui.md` nor a cron job.
- **Outside:** it answers as expected, unless a step says otherwise.

### At least

- A step says at least what comes back. What it leaves out is not checked;
  an absence that matters is said: `Atlas shows "Booked", without its
  title.`
- `Start:` says at least what holds. What it leaves out is free, since it
  changes no step; what could change one is said, e.g. `No user.`

### What an abuse scenario claims

It plays one attempt, and shows that the mitigation stops this one. That
none succeeds is the promise of
[the ruling](security.md#what-a-ruling-promises), checked by reasoning.
What `Accepted:` leaves is not played.

### Obligations

- **Start:** the state can be reached by operations from the initial state,
  so it meets the invariants; each open page can show it.
- **Walk:** each action is available at its step, and each thing got back
  is what the operations and the interfaces give, whatever `Start:` leaves
  free.
- **Attack:** the attacker is an actor of the threat, and its requests
  cross the boundary of the threat.

## What it holds

By the silver rule, the journeys worth trying: the main paths of a user,
and an abuse scenario for each threat worth playing end to end. Each
statement has its own test: no scenario per operation.

## Where it lives

- At the top level, or in a domain when it uses only the interfaces of
  that domain and of the domains it depends on.
- A large one may be a folder, `_scenarios/`, as
  [a folder of one kind](README.md#folders-of-one-kind) says: one
  scenario per file, `/scenarios/checkout` for
  `_scenarios/checkout.md`.

## Coverage

- Each scenario is covered by one end-to-end test, citing its path,
  e.g. `/scenarios/first-booking`.
- A threat under `Plays:` of a scenario is covered by the test
  of that scenario.
