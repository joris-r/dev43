# Dev43 v5: syntax and semantics of ui.md (draft)

Dec 23, 2026 · draft for review

The syntax says what a `ui.md` may contain. The semantics says what the
screen does at each step. The syntax is the current one, made explicit.
The semantics is new: the UI is purely event-driven, and an answer to a
run is a trigger like any other.

## 1. Syntax

Notation: `::=` defines, `|` separates choices, `[ x ]` is optional,
`{ x }` repeats zero or more times, `"…"` is fixed text, `<…>` is free
text. One rule per line of the document; nesting is by indentation.

### Document

```
document   ::= [ anonymous ] { section }
anonymous  ::= [ inputs ] [ statements ] [ general-outcomes ]
section    ::= "## " kind " " <name>
               [ route | given ] [ text ] [ view ] [ statements ] [ events ]
kind       ::= "Page" | "Dialog" | "Component"
```

- `route` only in a page; `given` only in a dialog or a component.
- In `_ui/`, one file per section, its title in place of the heading.

### Clauses

```
inputs     ::= "Inputs:"     { "- `" <input> "`: " <source> }
statements ::= "Statements:" { "- [" tag "] " <rule> }
general-outcomes
           ::= "Outcomes:"   { "- [" case "] " <outcome> }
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
close      ::= "closes" [ " the dialog" ]
go         ::= "goes to Page " <name>
```

- The actions are in this order: changes, run, raise, open, close, go.
- An event holds at most one `run`.
- `run-clauses` appear only after a `run`.
- `on a ./rename` means one control among the rows; the event acts on
  its row.

### Outcomes

```
run-clauses ::= [ invalid ] [ outcomes ] [ no-answer ]
invalid     ::= "Invalid:"    { "- [" <input> "]"  outcome-actions }
outcomes    ::= "Outcomes:"   { "- [" case "]"     outcome-actions }
no-answer   ::= "No answer:"  "- [" tag "]"        outcome-actions
outcome-actions
            ::= { "    - " ( change | raise | open | close | go ) }
```

- `outcomes` lists exactly the cases of the operation, minus those
  `general-outcomes` answers.
- `no-answer` is required when the run crosses a network.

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
its own: a step never holds another step.

**Event step.** The event's actions apply to its display, in order:

- **Change:** sets the named elements of the display, and only those.
- **Run:** checks the inputs in the order of the operation's
  `Inputs:`. If one is not of its type, its `Invalid:` outcome applies
  in this same step, and nothing is sent. Otherwise the run is sent
  and added to pending. The step goes on at once: nothing waits for
  the answer.
- **Raise:** the trigger `<event> from <element>` occurs in the parent
  display, with the values.
- **Open:** creates a display of the dialog, its elements at their
  initial values, under this display.
- **Close:** removes this display and every display under it. Then
  `close of <element>` occurs in its parent display.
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

A case the run does not list is answered by `general-outcomes`, in the
display that sent the run.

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

- The syntax is unchanged, but these rules become explicit: at most one
  run per event, the order of actions, the forms of `closes` and
  `goes to`.
- New meaning: an outcome is a step of its own; a late outcome only
  triggers follow-ups; a display is distinct from its section; answers
  arrive in any order; a step never holds another step.
- `arrival` occurs at the creation of every display, dialogs and
  components included.
- An element may follow the runs pending from its display.
- The wording "also while a run waits" becomes unnecessary in the View
  and Events rules, and in `dev43:core`.
- The defaults of point 1 of [improve-ui.md](improve-ui.md) are no
  longer needed. Tool-lending fixes its double clicks in its own
  specification, and bug 3 with a follow-up on
  `/ui/dialog-member-removal/remove-click/removed`.
