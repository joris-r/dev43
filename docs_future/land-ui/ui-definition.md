# Dev43 v5: syntax and semantics of ui.md (draft)

Dec 23, 2026 · draft for review

The syntax says what a `ui.md` may contain. The semantics says what the
screen does at each step. The syntax is the current one, made
explicit, with these additions: a dialog raises events, its holder
may close it, and outcomes have shorter forms. The semantics is new: the UI is purely event-driven, and
an answer to a run is a trigger like any other.

## 1. Syntax

Notation: `::=` defines, `|` separates choices, `[ x ]` is optional,
`{ x }` repeats zero or more times, `"…"` is fixed text, `<…>` is free
text. One rule per line of the document; nesting is by indentation.

### Document

```
document   ::= [ anonymous ] { section }
anonymous  ::= [ inputs ] [ statements ] [ general-outcomes ]
               [ general-no-answer ]
section    ::= "## " kind " " <name>
               [ route | given ] [ text ] [ view ] [ statements ] [ events ]
kind       ::= "Page" | "Dialog" | "Component"
```

- In `_ui/`, one file per section, its title in place of the heading.

The three kinds follow the same rules. What differs comes from what
each is:

| | Page | Dialog | Component |
|---|---|---|---|
| `Route:` | yes | — | — |
| `Given:` | — | yes, fixed | yes, live |
| Held as | root of the screen | `Dialog X, closed`, opened by an event | `Component X`, shown with its holder |
| `closes`, and `close of` in its holder | — | yes | — |
| `raises` | — | yes | yes |

- A dialog's values are given by `opens`, an action: they are taken
  when it opens. A component's are given in the view, which follows
  them: they stay up to date.
- A held section never cites its holder's elements: it gets values
  only through `Given:`. It may follow any outcome.

### Clauses

```
inputs     ::= "Inputs:"     { "- `" <input> "`: " <source> }
statements ::= "Statements:" { "- [" tag "] " <rule> }
general-outcomes
           ::= "Outcomes:"   { "- [" case "] " <outcome> }
general-no-answer
           ::= "No answer:"  "- [" tag "]" outcome-actions
route      ::= "Route:"      "- `" <route pattern> "`"
given      ::= "Given:"      { "- `" <name> ": " type "`" [ ", " <meaning> ] }
text       ::= "Text:"       { "- " contents-path }
view       ::= "View:"       element { element }
events     ::= "Events:"     event { event }
```

### Elements

```
element    ::= number ". " [ "[" tag "] " ] content { nested element }
content    ::= <description> ": " state
             | "Dialog " <name> ", closed"
             | "Component " <name> [ " with " values ]
state      ::= "initially " <value>
             | <what it follows> [ ", across pages" ]
```

- A followed value may cite `the last <outcome path>`.

### Events

```
event      ::= "- [" tag "] On " trigger ":"
                 { "  - " action }
                 [ run-clauses ]
             | "- [" tag "] On any of:"
                 { "  - " trigger }
               "  Does:"
                 { "  - " action }
                 [ run-clauses ]

trigger    ::= "arrival"
             | "start"
             | "every " <duration>
             | <action name> " on " [ "a " ] element-ref
             | <event name> " from " element-ref
             | "close of " element-ref
             | outcome-path

action     ::= change | run | raise | open | close | go
change     ::= element-ref { ", " element-ref } " " <what it shows>
run        ::= "runs " operation-path
               [ " with " binding { ", " binding } ]
binding    ::= "`" <input> "` from " <source>
raise      ::= "raises " <event name> [ " with " element-ref { ", " element-ref } ]
open       ::= "opens " element-ref [ " with " binding { ", " binding } ]
close      ::= "closes" [ " the dialog" | " " element-ref ]
go         ::= "goes to Page " <name>
```

- The actions are in this order: changes, run, raise, open, close, go.
- An event holds at most one `run`.
- `run-clauses` appear only after a `run`.
- `on a ./rename` means one control among the rows; the event acts on
  its row.
- `closes` alone, or `closes the dialog`, is in a dialog and closes
  it. `closes ./<dialog>` is in its holder.

### Outcomes

```
run-clauses ::= [ invalid ] [ outcomes ] [ no-answer ]
invalid     ::= "Invalid:"    { "- " tags  outcome-actions }
outcomes    ::= "Outcomes:"   { "- " tags  outcome-actions }
no-answer   ::= "No answer:"  "- [" tag "]"  outcome-actions
tags        ::= "[" tag "]" { ", [" tag "]" }
outcome-actions
            ::= { "    - " ( change | raise | open | close | go ) }
              | "    - nothing: " <why it cannot happen>
```

- `outcomes` lists exactly the cases of the operation, minus those
  `general-outcomes` answers; `invalid`, exactly the inputs that can
  be not of their type.
- **Grouped tags:** several cases sharing one outcome are on one line,
  `- [member], [other], [not-member]`. Each keeps its own path.
- **An outcome that cannot happen** is tagged `[!<case>]`, its one
  action `nothing: <why it cannot happen>`, e.g.
  `nothing: ./start and ./end offer only valid slots`. No test cites
  it; the soundness check verifies the reason.
- `no-answer` is required when the run crosses a network, unless
  `general-no-answer` answers it. The shared one names elements every
  section running such a run holds, e.g. `./message`.
- Every shortcut expands into the long form, one line per tag, which
  `check.py` can produce. There is no "all other cases": a case added
  later would be answered without anyone choosing it.

### Paths

```
element-ref  ::= "./" tag | section-path "/" tag
outcome-path ::= ( "./" | section-path "/" ) event-tag "/" outcome-tag
section-path ::= [ "/" <domain> ] "/ui/" kind-lowercase "-" <name-slug>
```

## 2. Semantics

### State

- **Display:** one showing of a section on screen. It holds its
  section, its given values, its parent display (the one holding it),
  and the value of each element that keeps a value.
- **Page display:** a display of a section `Page`, the one kind with
  a `Route:`. Exactly one is on screen at a time.
- **Screen:** a tree of displays. Its root is the page display. Under a
  display are the components it holds and the dialogs it has opened.
- **Pending:** the runs sent and not answered. Each knows its event and
  the display that sent it.
- **Record:** for each outcome path, its last occurrence and its
  result. It is what `the last …` reads. It is kept per page display,
  for its dialogs and components too, or for the whole run of the UI
  with `across pages`.

An element of the view either keeps a value or follows something:

- **Keeps a value**, e.g. `initially hidden`: events set it, and the
  display stores it until another event changes it.
- **Follows something**, e.g. `the login of the last ./show/signed-in`:
  no event sets it, and the display stores nothing for it. Its value
  is computed from what it follows: the record, the clock, a given
  value, another element, or the runs pending from this display.

### Steps

The UI moves by steps, one at a time; each step is atomic. A step
starts with a trigger occurring in a display, and runs every event of
that display whose trigger matches. A trigger that a step causes, e.g.
a raise, a `close of` or an `arrival`, occurs after it, in a step of
its own: a step never holds another step. The triggers a step causes
occur in the order of its actions, e.g. a raise before the `close of`
of the same dialog.

**Event step.** The event's actions apply to its display, in order:

- **Change:** sets the named elements of the display, and only those.
- **Run:** checks the inputs in the order of the operation's
  `Inputs:`. If one is not of its type, its `Invalid:` outcome applies
  in this same step, and nothing is sent. Otherwise the run is sent
  and added to pending. The step goes on at once: nothing waits for
  the answer.
- **Raise:** the trigger `<event> from <element>` occurs in the parent
  display, with the values as they are now, even if this display
  closes in the same step.
- **Open:** creates a display of the dialog, its elements at their
  initial values, under this display. Its given values are taken now.
- **Close:** `closes` removes this display, `closes ./<dialog>` the
  dialog open in that element, whichever display it is. Every display
  under it goes too. Then `close of <element>` occurs in the holder.
  A dialog already closed: nothing happens, and no `close of`.
- **Go:** removes the page display and every display under it, then
  creates the new page display.

**Answer step.** An answer arrives for a pending run: a case with its
result, or no answer (failure or delay). The run leaves pending, and:

1. The record keeps this outcome, with its result.
2. If the display that sent the run is still on screen, the outcome's
   actions apply to it. Otherwise none applies, `goes to` included: a
   follow-up in a display on screen says what a late result does.
3. In either case, every display on screen with an event triggered by
   this outcome path gets that trigger: its follow-ups.

A case the run does not list is answered by `general-outcomes`, and
no answer by `general-no-answer` when the run has none, in the display
that sent the run. Its path stays the run's: `./<event>/<tag>`.

`nothing: …` changes nothing on screen. The outcome is still recorded,
and its follow-ups fire.

**Other triggers.**

- `arrival`: each time a display is created: a page on its route or
  by `goes to`, a dialog when it opens, a component with the display
  holding it.
- `start`: at the first page display of a run of the UI, in every
  display then on screen.
- `every <duration>`: while the display is on screen.
- An action of the person on a control: in the display holding it.

After each step, the followed elements are computed again.

### What follows from it

- **Nothing waits.** After a run is sent, its display keeps what it
  shows, and the person can act on it.
- **A double click sends two runs.** Two answers arrive, and each
  outcome applies. To prevent it, the specification says so, e.g.
  `[register] Button "Register member"; disabled while a run of
  ./register-click waits`.
- **Answers arrive in any order.** `the last ./show/result` is the
  last to arrive. Where another order matters, the specification says
  how, with its own elements and events.
- **A reopened dialog is a new display.** A late answer of the closed
  one changes nothing in it.
- **"While a run of ./<event> waits" is defined:** pending holds a
  run of that event sent from this display.

## 3. What changes from docs/specification/ui.md

- The syntax is kept, and these rules become explicit: at most one
  run per event, the order of actions, the forms of `closes` and
  `goes to`.
- New meaning: an outcome is a step of its own; a late outcome only
  triggers follow-ups; a display is distinct from its section; answers
  arrive in any order; a step never holds another step.
- `arrival` occurs at the creation of every display, dialogs and
  components included.
- An element may follow the runs pending from its display.
- A dialog raises events, like a component. Its holder may close it,
  with `closes ./<dialog>`.
- A dialog's given values are fixed when it opens; a component's stay
  up to date.
- A held section never cites its holder's elements.
- Shorter outcomes: grouped tags, a shared `No answer:`, and
  `[!<case>]` with `nothing: <why>`. The rule of
  [README.md, Interfaces](../../docs/specification/README.md#interfaces),
  one line per case, becomes one tag per case, several tags sharing a
  line, for `ui.md`, `api.md` and `outbound.md`.
- An outcome of the anonymous section is cited per run,
  `./<event>/<tag>`.
- The wording "also while a run waits" becomes unnecessary in the View
  and Events rules, and in `dev43:core`.
- The defaults of point 1 of [improve-ui.md](improve-ui.md) are no
  longer needed. Tool-lending fixes its double clicks in its own
  specification, and bug 3 with a follow-up on
  `/ui/dialog-member-removal/remove-click/removed`.
