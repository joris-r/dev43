# scenarios.md

The journeys through the software, each from a starting state, step by
step. Each is one end-to-end test, and the human tries the software
by them.

## Skeleton

```
# <domain>: scenarios

## <Scenario>

Plays:
- <path of a threat>

Start:
- <A fact of the starting state.>

Steps:
1. <An action through an interface, or what the actor then gets
   back.>
```

## Sections

- One section per scenario, named after it.
- `Plays:` comes first in an abuse scenario only: the paths of the
  threats it plays, one per item.
- Then `Start:`, the starting state, one fact per item.
- Then `Steps:`, a numbered list.
- No tags: neither the scenario nor its steps.

## Steps

- A step is an action through an interface, or what the actor then
  gets back:
  - an action: a trigger of `ui.md`, or a call of `api.md`, e.g. a
    command, a cron job, a webhook;
  - what comes back: a display, an answer, or a send of
    `outbound.md`, e.g. the email the user receives.
- The actor is whoever acts at the step: a person, or something
  outside the software.
- Each action is available at its step, and each thing got back is
  what the operations and the interfaces give.
- In plain words; an exact value only when it is the point of the
  step.

## Abuse scenarios

- An abuse scenario has an attacker of `security.md` as its actor,
  and its `Plays:` cites the threats it plays.
- Its steps are requests across a boundary of `security.md`, beyond
  what the UI offers when the attack needs it, e.g. a forged request.
- It ends on the refusal or the limit a mitigation states.

## What it holds

- By the silver rule, the journeys the human wants to try: the main
  paths of a user, and an abuse scenario for each threat the human
  wants played end to end. Each statement has its own test: no
  scenario per operation.
- A scenario adds no rule: what it shows follows from the model, the
  operations and the interfaces. A thing shown that no statement
  gives is a missing statement, added to its document.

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
- Each path under `Plays:` is a threat, tagged without `!`.

A web application where associations share a schedule, with the
threats of `security.md`:

```
# Schedule: scenarios

## First booking

Start:
- Ann is a member of the association Riverside.
- She is signed out.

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
- Ann is signed in.

Steps:
1. An attacker calls the schedule of Riverside with random session
   ids.
2. Each call answers the sign-in page.
```
