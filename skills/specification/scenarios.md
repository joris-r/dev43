# Writing scenarios.md

## Logic

A scenario is a journey the human wants to see work: an end-to-end test,
and the way the human tries the software. It adds no rule: what it shows
follows from the other documents. If a step shows something none of them
states, a statement is missing there.

## Form

```
## <Scenario>

Plays:
- <path of a threat>

Start:
- <A fact of the state, or the page someone has open.>

Steps:
1. <An action, or what its actor then gets back.>
```

## Constraints

- An action is a trigger of `ui.md` or a call of `api.md`, available at
  that step. What comes back is a display, an answer or a send.
- `Start:` is one moment: facts of a state that operations can reach, the
  time when it matters, and the pages open, as just shown. What depends on
  an order goes in `Steps:`, e.g. a page opened before a change it does not
  show.
- What `Start:` leaves out is free: say what could change a step. A step
  says at least what comes back: say an absence that matters.
- A step is over once all it causes is done. Time moves only as much as a
  step says: `Within a minute, Ben's grid shows Atlas free.`
- Each action says who does it: a first name when several people act,
  "the user" when there is one.
- `Plays:` is only for an attack. The attacker is an actor of the threat,
  given in `Start:` by its name in `security.md`: `Mallory, Staff, is
  signed in.` The steps are requests across the boundary of the threat,
  beyond what the UI offers when needed. It ends on what stops this
  attempt, then on the asset left intact when that can be seen. The threats
  it plays have `Mitigated:`, and no `!`.
- No tags.
- It is at the top level, or in a domain when it uses only the
  interfaces of that domain and of those it depends on.

## Advice

- Choose the main paths of a user, and an attack for each threat the human
  wants played. Each statement already has its own test: a scenario per
  operation brings nothing.
- Write the steps in plain words, with an exact value only when it is the
  point of the step.
