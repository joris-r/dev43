# Writing scenarios.md

## Logic

A scenario is a journey the human wants to see work: an end-to-end test,
and the way the human tries the software. It adds no rule: what it shows
follows from the other documents. If a step shows something none of them
states, a statement is missing there.

Choose the main paths of a user, and an attack for each threat the human
wants played. Each statement already has its own test: a scenario per
operation brings nothing.

## Form

```
## <Scenario>

Plays:
- <path of a threat>

Start:
- <A fact of the starting state.>

Steps:
1. <An action, or what the actor then gets back.>
```

## Constraints

- An action is a trigger of `ui.md` or a call of `api.md`, available at
  that step. What comes back is a display, an answer or a send. Plain
  words; an exact value only when it is the point of the step.
- `Plays:` is only for an attack. Its actor is an attacker of
  `security.md`; its steps are requests across a boundary, beyond what
  the UI offers when needed; it ends on the refusal or the limit that
  stops it. The threats it plays have no `!`.
- No tags.
- It is at the top level, or in a domain when it uses only the
  interfaces of that domain and of those it depends on.
