# scenarios.md

The journeys through the software, each from a starting moment, step by
step. Each is one end-to-end test, and the human tries the software
by them.

A scenario adds no rule: what it shows follows from the model, the
operations and the interfaces. A thing shown that no statement gives is a
missing statement, added to its document.

## Syntax

### Skeleton

```
## <Scenario>

Plays:
- <path of a threat>

Start:
- <A fact of the state, or the page someone has open.>

Steps:
1. <An action through an interface, or what its actor then gets
   back.>
```

- One section per scenario, named after it. The anonymous section is empty.
- `Plays:` is in an abuse scenario only: the threats it plays.
- `Start:` has one fact per item. Without it, any moment suits.
- There are no tags: neither the scenario nor its steps.

### Start

`Start:` holds one moment, with two kinds of facts:

- the state, and the time when it matters: `Ana holds Atlas tomorrow from
  10:00 to 11:00.`
- the page someone has open, as it is when just shown: `Ben is on the grid
  of tomorrow.` Without it, no page is open.

It also says what sets each actor apart, when it matters: `Ana is signed in.`

### Steps

- A step is an action through an interface, or what the actor then
  gets back, or both:
  - an action: a trigger of `ui.md`, or a call of `api.md`, e.g. a
    command, a cron job, a webhook;
  - what comes back: a display, an answer, or a send of
    `outbound.md`, e.g. the email the user receives.
- Each action says who does it: a first name when several people act,
  "the user" when there is one. Something outside the software may act
  too: `The nightly job runs.`

### Grammar

The notation is the one of [README.md](README.md#grammar), as is `tag`. In
`_scenarios/`, each section is a file, its title in place of the heading.

```
document    ::= { scenario }
scenario    ::= "## " <name> [ plays ] [ start ] steps

plays       ::= "Plays:"       "- " threat-path { "- " threat-path }
start       ::= "Start:"       { "- " <a fact> "." }
steps       ::= "Steps:"       step { step }
step        ::= number ". " ( <action> [ ": " <what comes back> ]
                            | <what comes back> ) "."

threat-path ::= [ "/" <domain> ] "/security/" <boundary> "/" tag
```

## Well-formedness

The conditions on every document are in
[README.md](README.md#well-formedness); here are those of the scenarios.

### [scenarios]

- There are no tags.
- A scenario has `Steps:`, a numbered list.
- A path under `Plays:` is a threat with `Mitigated:`, its tag without `!`:
  nothing stops one that has only `Accepted:`.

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

- [scenario-start] Operations can reach the state of `Start:` from the initial
  state, so it meets the invariants; each open page can show it. What it
  leaves out changes no step. What depends on an order is in `Steps:`, e.g. a
  page opened before a change it does not show.
- [scenario-walk] Each action is available at its step, and each thing got
  back is what the operations and the interfaces give. An attacker may also
  send a request across a boundary of `security.md` that the UI does not
  offer, e.g. a forged one.
- [scenario-attack] The attacker is an actor of each threat played, and its
  requests cross the boundary of that threat. What stops the attack is a
  statement that its `Mitigated:` cites.
- `/specification/placement` also requires: a scenario is at the top level, or
  in a domain when it uses only the interfaces of that domain and of the
  domains it depends on.

### What a test establishes

- A scenario: one end-to-end test, citing its section, e.g.
  `/scenarios/first-booking`, does its actions in order and checks what each
  step says comes back. It also covers the threats under `Plays:`.

## Advice

- The journeys worth trying: the main paths of a user, and an abuse scenario
  for each threat worth playing end to end. Each statement has its own test:
  no scenario per operation.
- The steps are in plain words, with an exact value only when it is the point
  of the step.
- In an abuse scenario, `Start:` gives the attacker by the name it has in
  `security.md`: `Mallory, Staff, is signed in.` It ends on what stops the
  attack, then on the asset left intact, when that can be seen.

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
