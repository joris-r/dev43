# ui.md

What a person sees and does: the pages, their elements, and the
events that change them, call another [part](technical.md#parts), or run an
operation of their own part. It is an [interface](interfaces.md), and follows
what is said there.

The UI is event-driven: a trigger changes elements and sends calls at
once, and the answer to a call is a trigger of its own.

## Syntax

### Skeleton

```
Part:
- <part>

Default inputs:
- `<input>`: <what every call or run gives it, e.g. the board of the
  route>.

Rules:
- [<tag>] <A mapping by type, e.g. what a value kept by the browser
  that is not of its type is read as.>

Default outcomes:
- [<case>] <Outcome of a case several operations share, for every page.>

Default failure:
- [<tag>]
  - ./message shows <what failed>
- [<failure or refusal of the call>]
  - ./message shows <what is not available>

## Page <name>

Route:
- `<route>`

Text:
- /contents/<text>

View:
1. [<tag>] <Element>: <what it shows>; initially <its value>.
   1. [<tag>] <Element inside it.>
2. [<tag>] <Element>: <what it follows>, <if not always>.
3. [<tag>] <Control> "<label>"; disabled while a call of
   ./<control>-<action> waits.
4. [<tag>] Dialog <name> or Component <name>, closed.
5. [<tag>] <Element>: text /contents/<text>, showing <values>.
6. [message] Message; initially hidden.

Rules:
- [<tag>] <Rule on those elements.>

### <control>-<action>

On:
- <action> on ./<control>

Does:
- calls <call of an api.md> with `<input>` from <source>

Invalid:
1. [<input>]
   - <change>
2. [<tag>] When <condition on the inputs>:
   - <change>

Outcomes:
- [<case>]
  - <change>
- [<case>], [<case>]
  - <change>
- [!<case>]
  - nothing: <why it cannot happen>

Failure:
- [<tag>]
  - <change>
- [<failure or refusal of the call>]
  - <change>

### <what it does>

On:
- arrival
- start
- every <duration>
- <event> from ./<dialog or component>
- close of ./<dialog>
- <path of an outcome>
- <call>: <case>, <case>
- <operation>: any answer or none

Does:
- <change, call or run>
- closes ./<dialog>
```

- The anonymous section is there when needed. Then comes one section per page,
  dialog or component, a piece held by several sections, e.g. a header.
- A page starts with `Route:`; a dialog or a component with `Given:`,
  its values, when it has some.
- `View:` holds the elements, `Rules:` the rules on what they show and
  how they react.
- A path is `./<tag>` for an element or a rule, `./<event>` for an event,
  `./<event>/<outcome>` for an outcome.

### View

- The elements are a numbered tree in display order: top to bottom,
  then left to right; nesting follows the screen.
- An element is tagged when a test, a rule or an event points at
  it. Its path is `./<tag>`, also when nested.
- A page's document title, when it matters, is its first element.
- An element states one of:
  - its initial value, e.g. `initially empty`, `initially hidden`;
  - what it follows, e.g. its data, the clock, another
    element, the last occurrence of an outcome, or a call of its
    section waiting for its answer: `if not started`, `the day
    of the last ./show/day`, `disabled while a call of ./save-click
    waits`; across pages when it says so: `the track of the
    last /ui/page-album/play-click/playing, across pages`.
- An area whose content changes, e.g. a list, or a text saying there is
  none, holds each of them as a child.
- The element holding a dialog or a component names it, a component with its
  values.

### Events

- An event is a `###` under the clauses of its section, or a `##` in `_ui/`,
  where the title of the file stands for the section.
- Its heading is the last segment of its path, in place of a tag: the tag of
  its control then its action when an action on a control triggers it, e.g.
  `### save-click`, `### title-escape`, and else what it does, e.g.
  `### show`. It takes no `!`: an event has a test, also when it has no
  outcome.
- `On:` holds its triggers, and any of them triggers it; `Does:`, what it
  does; `Invalid:`, `Outcomes:` and `Failure:`, the
  [outcomes](#outcomes) of its call or its run.
- An item of what an event does carries no punctuation at its end.

### Triggers

A trigger is usually one of:

- `arrival`: its section comes on display;
- `start`: the first arrival of a run of the UI;
- `every <duration>`: a timer;
- an action on a control, `<action> on <element>`, named by the
  project, e.g. `click on ./save`, `change of ./from`,
  `escape on ./dialog`; `on a ./rename` for a control repeated in
  rows, the event acting on its row;
- an event a dialog or a component raises, `<event> from
  <element>`, the element holding it, e.g. `submit from ./form`;
- a dialog closing, `close of <element>`, the element holding the
  dialog;
- a follow-up, an outcome by its path, e.g.
  `./save-click/renamed` in its section,
  `/ui/dialog-rename/save-click/renamed` in another;
- a follow-up by call, the call then the cases that count,
  whichever section of the same instance sent it, e.g. the same tab:
  `/api/register-member: signed-out, registered`; or, whatever the
  answer and also when none comes,
  `/api/remove-member: any answer or none`. An operation of the UI's own
  part stands there the same way;
- a message from another part, by the path of its send:
  `message /outbound/day-changed`.

Any other occurrence the page can notice is a trigger too, in plain words,
e.g. `Ctrl+S, wherever the focus is`, `the network comes back`, or
`5 seconds after ./message was last shown`.

### Actions

An event usually does any of, in this order:

- changes elements of its section:
  - `./message shows <value>`: gives it the value, and shows it;
  - `./login shown`, `./login hidden`;
  - `./content shows only ./list, ./name`: shows these children of
    `./content`, and hides its others. A child may have a condition:
    `./list if it holds an item, ./none otherwise`;
  - another state, e.g. `./title empty`, `./save disabled`;
- calls the `api.md` of another part, `calls /boards/api/rename`, or runs
  an operation of its own part, `runs <operation>`: at most one of
  both;
- raises an event to the section holding its dialog or component,
  with values: `raises submit with ./login, ./password`;
- opens a dialog, given values;
- closes: its own dialog, `closes`, or a dialog it holds,
  `closes ./<dialog>`;
- goes to a page, then says what the page receives, e.g.
  `goes to Page Day, the date after`:
  - `goes to Page <name>`, a page of the same document;
  - `goes to /planning/ui/page-schedule`, by its path, a page of another
    document that this one may cite;
  - `` goes to `/association/<slug>` ``, by its route, a page of a domain
    this one does not depend on, or several pages with the same route.
    The event says what `<slug>` stands for.

Any other effect a test can observe is an item too, in plain words, at its
place in the order, e.g. ``saves the file `members.csv`, containing the
rows of ./members`` or `moves the focus to ./title`. It stands for no call, no
run and no change of the state: these keep their form.

An item may have a condition on what the display shows or was given:
`closes if ./title is empty`, then `./title empty otherwise`, `otherwise`
being when the condition of the item before does not hold.

### Outcomes

Each outcome of a call or a run is tagged, then says what it does, one item
each:

- `Invalid:`, when the call is not sent, or the operation not run:
  - first, one outcome per input whose source can hold a
    value not of its type, e.g. a text field for a `/model/login`,
    tagged with the input's name;
  - then those of the values that no guard of the operation accepts, each with
    its condition, under a tag that is neither an input nor a case:
    `` - [by-zero] When `b` is 0: ``;
  - they are numbered when there are several, since they are read in order.
- `Outcomes:`, one per case of the operation, unless a default answers it.
- `Failure:`, for a call, or a run with a fetch:
  - the general outcome, for an answer that names no case, or no answer. The
    project names its tag;
  - others, when needed, to tell apart what the `api.md` answers without
    running the operation: a failed fetch, by the tag of its `Failure:` there,
    or a refusal, by the tag of an item of `Invalid:` there, each its own or a
    default.
- `Default failure:` has the same form, with an outcome per failure or refusal
  of the calls it answers.
- An outcome that cannot happen is tagged `[!<tag>]`, its one item
  `nothing: <why it cannot happen>`, e.g.
  `nothing: ./start and ./end offer only valid slots`.

A page sending a file that the server reads, then completes from outside:

```
Failure:
- [failed]
  - ./message shows "No answer: see the list before trying again."
- [unreadable]
  - ./message shows "This file cannot be read. Nothing was imported."
```

In the `api.md`, `[unreadable]` is an item of `Invalid:`, checked before any
fetch.

### Grammar

The notation is the one of [README.md](README.md#grammar), as are `tag` and
`tags`; `part`, `default-inputs`, `call-path` and `outbound-path` are those of
[interfaces.md](interfaces.md#grammar), `operation-path` the one of
[operations.md](operations.md#grammar), `type` the one of
[model.md](model.md#grammar). In `_ui/`, each section is a file, its title in
place of the heading.

```
document    ::= [ anonymous ] { section }
anonymous   ::= [ part ] [ default-inputs ] [ rules ]
                [ default-outcomes ] [ default-failure ]
section     ::= "## " kind " " <name>
                [ route | given ] [ text ] [ view ] [ rules ]
                { event }
kind        ::= "Page" | "Dialog" | "Component"

rules       ::= "Rules:"       { "- [" tag "] " <rule> }
default-outcomes
            ::= "Default outcomes:"
                               { "- " tags ( <outcome> | outcome-items ) }
default-failure
            ::= "Default failure:"
                               failures
route       ::= "Route:"       "- `" <route> "`"
given       ::= "Given:"       { "- `" <name> ": " type "`"
                                 [ ", " <meaning> ] }
text        ::= "Text:"        { "- " contents-path }
view        ::= "View:"        element { element }

element     ::= number ". " [ "[" tag "] " ] content { element }
content     ::= <element> ": " state
              | "Dialog " <name> ", closed"
              | "Component " <name> [ " with " <values> ]
state       ::= "initially " <value>
              | <what it follows> [ ", across pages" ]

event       ::= "### " <last segment of its path>
                on does [ answers ]
on          ::= "On:"          "- " trigger { "- " trigger }
does        ::= "Does:"        "- " action { "- " action }
trigger     ::= "arrival" | "start" | "every " <duration>
              | <action> " on " [ "a " ] element-ref
              | <event> " from " element-ref
              | "close of " element-ref
              | outcome-path
              | ( call-path | operation-path )
                ": " ( case { ", " case } | "any answer or none" )
              | "message " outbound-path
              | <another occurrence, in plain words>
action      ::= ( change | call | run | raise | open | close | go | effect )
                [ " if " <condition> | " otherwise" ]
effect      ::= <another observable effect, in plain words>
change      ::= element-ref { ", " element-ref } " " new-state
              | element-ref " shows only " child { ", " child }
new-state   ::= ( "shows " | "show " ) <value>
              | "shown" [ ", " <value> ]
              | "hidden" [ ", " <condition> ]
              | <another state, e.g. "empty", "disabled">
child       ::= element-ref [ " if " <condition> | " otherwise" ]
call        ::= "calls " call-path
                [ " with " binding { ", " binding } ]
run         ::= "runs " operation-path
                [ " with " binding { ", " binding } ]
binding     ::= "`" <input> "` from " <source>
raise       ::= "raises " <event>
                [ " with " element-ref { ", " element-ref } ]
open        ::= "opens " element-ref [ " with " binding { ", " binding } ]
close       ::= "closes" [ " the dialog" | " " element-ref ]
go          ::= "goes to " ( "Page " <name> | page-path | "`" <route> "`" )
                [ <what the page receives> ]

answers     ::= [ invalid ] [ outcomes ] [ failure ]
invalid     ::= "Invalid:"     ( "- " refusal
                               | number ". " refusal { number ". " refusal } )
refusal     ::= tags outcome-items
              | "[" tag "] When " <condition> ":" outcome-items
outcomes    ::= "Outcomes:"    { "- " tags outcome-items }
failure     ::= "Failure:"     failures
failures    ::= "- " tags outcome-items { "- " tags outcome-items }
outcome-items
            ::= { "  - " action }
              | "  - nothing: " <why it cannot happen>

element-ref ::= "./" tag | section-path "/" tag
outcome-path
            ::= ( "./" | section-path "/" ) tag "/" tag
section-path
            ::= [ "/" <domain> ] "/ui" [ "-" <interface> ]
                "/" kind-in-lowercase "-" <name>
```

- In `invalid`, the inputs come first, in the order of the operation's
  `Inputs:`, then the conditions.
- In `_ui/`, an event is a `##`.
- In `outcome-items`, an `action` is neither a `call` nor a `run`.
- `closes` alone, or `closes the dialog`, is in a dialog;
  `closes ./<dialog>` is in its holder.

## Well-formedness

The conditions on every document are in
[README.md](README.md#well-formedness), those on every interface in
[interfaces.md](interfaces.md#well-formedness); here are those of the UI.

`/specification/interfaces/interfaces` also requires, on the sections and
their elements:

- A section is `Page <name>`, `Dialog <name>` or `Component <name>`; a page
  has `Route:`.
- Each item of `Rules:` has a tag.
- A dialog or a component cites no element of a section holding it.
- Brackets only define a tag: a citation is a path.

On the events:

- The heading of an event is the last segment of a path, without `!`: lower
  case letters, digits and hyphens.
- An event has `On:`, then `Does:`.
- An element a trigger names is one of the section, a dialog for `close of`;
  a `message` is a send of an `outbound.md`. A trigger in plain words is left
  to the agents.
- A trigger by call gives cases of its operation, or `any answer or
  none`. The event does not make that call: each answer would send it again.
  An operation there is of the part of the document.
- An event makes at most one call or run, and an outcome none: a follow-up
  does.
- `closes` alone is in a dialog; `closes ./<tag>` names a dialog of the
  section.
- `` goes to `<route>` `` gives the route of a page of a `ui.md`, whatever
  the names of its values.

On the calls and the runs:

- Each input that the call does not give itself has a source: an element, a
  given value, a value of the route, a value raised by the trigger,
  `Default inputs:`, or `with`.
- `Invalid:`, `Outcomes:` and `Failure:` are under an event that calls or runs
  something.
- An outcome of `Invalid:` has the tag of an input, with no condition, or
  another tag and `When <condition>:`.
- `Failure:` holds one general outcome. Each other has the tag of an
  item of `Invalid:` that holds for the call in `api.md`, or of its `Failure:`
  there, its own or a default, when it has a fetch. An event that calls has
  `Failure:`, its own or a default.
- `Default failure:` holds one general outcome. Each other has the
  tag of a failure or a refusal, in `api.md`, of a call of its documents.
- When the general outcome of `Failure:` is `nothing:` and the call has a
  fetch, its failure has an outcome, of the event or a default.
- `nothing:` is the one item of an outcome tagged `[!<case>]`.

`/specification/unchecked` also lists:

- `Route:` is only in a page, `Given:` only in a dialog or a component.
- `raises` is in a dialog or a component.
- Each child of `shows only` is directly under its element in `View:`.
- The outcomes of `Invalid:` are in the order of the grammar, and numbered when
  there are several.
- A run without a fetch has no `Failure:`.

## Semantics

### State

- **Display:** one showing of a section on screen. It holds its
  section, its given values, the display holding it, and the value of
  each element that keeps a value, and whether it is shown or hidden. An
  element that follows something has none stored: it is computed from
  what it follows.
- **Screen:** a tree of displays. Its root is the one page display.
  Under a display are the components it holds and the dialogs it has
  opened. A component in a hidden element is still in the tree, "on
  screen" below: it keeps its values, its timers run and its follow-ups
  fire. An open dialog stays visible when the element holding it is
  hidden: only closing removes it.
- **Pending:** the calls sent and not answered, each with its event and
  the display that sent it.
- **Record:** for each outcome path, its last occurrence and its
  result, which `the last …` reads. It is kept per page display, for
  its dialogs and components too, or for the whole run of the UI with
  `across pages`.

### Elements

- An element that has an initial value keeps its value until an event changes
  it. One that follows something is always up to date.
- Beside its value, an element is shown or hidden. It is shown at first,
  unless it says `initially hidden`. It is visible when it is shown and
  every element holding it is too.
- An area that is `empty`, at first or by a change, has its children hidden.
  Their values stay: a field in it is not cleared.
- Every value shown says where it comes from: a given value, a value of the
  route, a result of an operation, another element, a definition of those, or
  something else the page has at hand, e.g. the name of the file chosen in
  ./file, or whether the browser is online.
- Arriving on a page or opening a dialog starts its elements from their initial
  values.
- Hiding or showing an element keeps its value, e.g. the text typed in a field.
- An event changes only the elements it names, and the children that a
  `shows only` hides. Undoing a change takes an event of its own. Typing in a
  field changes only that field.
- `View:` alone gives the place of an element: no event moves it.

### Pages, dialogs and components

The three follow the same rules. What differs comes from what each is:

- **A page** is the root of the screen, reached by its route.
- **A dialog** is opened by an event of its holder, in an element that says
  `Dialog <name>, closed`. Its given values are fixed, taken when it opens. It
  closes, and raises events.
- **A component** is shown with its holder, in an element that says
  `Component <name>`. Its given values are live: they follow the view that
  gives them. It raises events.

Between a holder and what it holds:

- A dialog or a component gets values only through `Given:`. It may follow any
  outcome.
- The holder may read the values it gave to a dialog, while the
  dialog is open, e.g. `` `item` from the `item` given to ./dialog, none
  when it is closed``: it says what it takes when there are none. What
  the person does in the dialog, e.g. a typed text, reaches the holder
  only through `raises`.

### Steps

The UI moves by steps, one at a time, each atomic. A step starts with
a trigger occurring in a display, and runs every event of that display
that it triggers. A trigger the step causes, e.g. a raise, a `close
of` or an `arrival`, occurs after it, in a step of its own, in the
order of the actions that caused it. After each step, the followed
elements are computed again.

**Event step.** The conditions of the actions are read first, on the display
as the step finds it. The actions that apply do so to the display, in order:

- **Change:** sets the named elements, and only those. `shows <value>`
  also shows the element; `shows only` sets which children of the element
  are shown, and no value.
- **Call:** checks the inputs in the order of the operation's
  `Inputs:`, then the conditions of `Invalid:`. The first input not of
  its type, or else the first condition that holds, gives its outcome,
  in this step, and nothing is sent. Otherwise the call is sent, joins
  pending, and the step goes on: nothing waits for the answer.
- **Run:** checks them the same way, then the operation makes its transition
  on this instance. Its answer step is the next step.
- **Raise:** `<event> from <element>` occurs in the holder, with the
  values as they are now, also when this display closes in the same
  step.
- **Open:** creates the dialog's display under this one, its elements
  at their initial values, its given values taken now. If a display is
  already open in that element, the new one replaces it: the old one is
  removed, with the displays under it, and no `close of` occurs.
- **Close:** `closes` removes this display; `closes ./<dialog>`, the
  display open in that element, whichever it is. The displays under
  it go too. Then `close of <element>` occurs in the holder. Closing
  a closed dialog does nothing.
- **Go:** replaces the page display, and all under it, with the new
  page's. When the server renders the pages, each one loaded is a new
  instance, and a new run of the UI: `start` occurs again, and the record
  and the pending calls of the former page are gone, `across pages` included.
  What the new page must know comes by its route, or from the state of the
  browser or of the server.
- **Effect in plain words:** happens as it says, and changes no element nor
  state. Nothing waits for its end.

**Answer step.** An answer arrives for a pending call, naming a case,
or no answer comes. The answer to a failed fetch or to a refused call takes the
outcome of `Failure:` with its tag, if there is one, or else the general one.
The call leaves pending, and:

1. the record keeps the outcome and its result;
2. if the display that sent the call is on screen, the outcome's items
   apply to it; otherwise none does, `goes to` included;
3. in either case, the follow-ups of the outcome fire in every display on
   screen: the events with a trigger that gives its path, or that gives the
   call with its case, or with `any answer or none`. The other instances,
   e.g. another tab, know nothing of it.

`nothing: …` changes nothing on screen; the outcome is still recorded,
and its follow-ups fire.

**Other triggers.** `arrival` occurs when a display is created: a page on its
route or from another page, a dialog when it opens, a component with the
section holding it, hidden or not, and not again when it is shown. `start`
occurs at the first page display of a run of the UI, e.g. opening it in a
browser tab or reloading it, in every display then on screen; `every
<duration>`, while its display is on screen; an action on a control, in the
display holding it, when the control is visible; a message, when it arrives, in
every display then on screen of the instances it is for; an occurrence in plain
words, when it happens, in every display then on screen whose section has the
event.

### Calls and runs

What is said of a call holds for a run too, but that a run is answered at
once, always. It has a failure only when an input of it comes from a fetch.

- An event gives each input that the call does not give itself, by its
  `Default inputs:` or its `With:` in `api.md`.
- An input takes, by its name, an element, a given value, a value of
  the route or a value its event raises, or else what `Default inputs:`
  gives. Any other input is bound in the call,
  ``calls <call> with `<input>` from <source>``, which replaces the default. A
  source may be a fetch of `outbound.md`.
- An input read from what an element shows is not computed, e.g. the
  language a button is for. A computed input belongs to an operation.

### Which outcome applies

- A default outcome applies in the section that
  sent the call, and is cited per call: `./<event>/<tag>`. The elements
  it names are in every section holding such a call, e.g. `./message`.
- An event replaces the outcomes of `Default failure:` one by one: its general
  outcome replaces the general one, whatever their tags; its outcome for
  a failure or a refusal, the one of the same tag. What it does not write,
  the default says.
- When neither the event nor a default has an outcome for a failure or a
  refusal, the general one covers it. One outcome alone, the default
  included, is the general one, whatever its tag.
- After the general outcome, the operation may have run or not. After that of a
  failed fetch or of a refusal, no operation ran.
- Each short form stands for the long one, one outcome per tag in its section,
  which [check.py](../../scripts/check.py) can produce.

### An answer that comes with another

A [channel](technical.md#channels) may say that an answer comes in the same
message as another:

- **With the page,** when the server renders it: the calls of the `arrival` of
  the page, and of the components it holds, are answered before anything is
  shown. Nobody sees the initial values. If the page does not come, there is
  no display: the browser shows its own error.
- **With the answer it follows,** e.g. a change whose answer brings the list
  as it now is: the refresh stays an event of its own, with its follow-up. If
  the message is lost, the change has no answer, and the refresh is not
  called.

Such a call never lacks an answer alone. When this holds for every trigger of
its event, the event says so, in place of the general outcome of any
`Default failure:`:

```
Failure:
- [!failed]
  - nothing: the answer comes with the page
```

When one of its triggers makes a call of its own, e.g. `every <duration>`, the
outcome is written as usual, for that one.

A failed fetch is an answer, and comes with the page or with the other answer:
a call with a fetch has the outcome of its failure beside `[!failed]`, its own
or a default. So does a call that `Invalid:` of the `api.md` may refuse to this
page, for each such refusal.

### What follows

- After a call is sent, its display keeps what it shows, and the person
  can act on it.
- A second click sends a second call, and both outcomes apply. A
  control that must act once says so: `disabled while a call of
  ./save-click waits`.
- Answers arrive in any order: `the last ./show/result` is the last to
  arrive. Where another order matters, the section says how, with its
  own elements and events.
- After no answer, the person tries again: the second call may find the change
  of the first. The operation answers it by something true, as
  [Concurrency](operations.md#concurrency) says.
- A late answer changes nothing on screen. What it must still do is a
  follow-up in a section on display, e.g. a page refreshing on an
  outcome of its closed dialog.
- A dialog opened again is a new display: a late answer of the closed
  one changes nothing in it.
- A follow-up fires in every display on screen, also in a dialog opened
  again since the call was sent. So it suits a refresh, which does no harm
  there, and not closing or going to a page. To close its holder, a dialog
  raises an event: it reaches only the display holding it. A dialog
  dismissed before the answer raises nothing: its holder stays open, and a
  follow-up keeps it up to date.

### Obligations

- [display] Every outcome of an operation has a display. A value of the state
  comes from the result of an operation, run by the section or by the one that
  gives it the value. Of the elements and the state, an event changes only what
  is on display.
- [plain] A trigger, an effect or a value in plain words is precise enough to
  test, says nothing that a usual wording already says, and hides no call, no
  run, no change of the state nor condition on it.
- [outcomes] The outcomes tell the truth, and are complete:
  - the general outcome of a failure says that the answer is not known, never
    that nothing was done;
  - `Invalid:` has an outcome for each input whose source can hold a value
    outside its type, unless the page cannot check it;
  - the reason of `nothing:` holds, for every trigger of the event;
  - every element a default names is in the section of each call it answers.
- [double-call] A control whose call changes the state is `disabled while a
  call of` its event `waits`, unless a second call leaves the state as one
  does.
- [refresh] A section stays right after each call that its instance may make
  while it is on display, itself, in a dialog or in a component: the outcome
  changes the elements, or a follow-up refreshes them. It is never `close of` a
  dialog, which may close before the answer. A trigger by call lists every case
  that changes what is shown.
- [loop] No chain of follow-ups comes back to its first event without an
  action of the person.
- `/specification/interfaces/parts` also requires that, when the server renders
  the pages, nothing follows an outcome of a page loaded before.
- A hidden element needs no value for `/specification/well-defined`. A page
  showing the name of the borrower of a tool says what it shows when there is
  none.

### What a test establishes

- An element or a rule: what is shown in that state, or after that outcome.
- An event: each of its triggers makes its call or runs its operation, each
  input from its source, or does what it says.
- An outcome: what it changes on screen, and what must not change.
- A `[!<case>]` outcome has no test: its reason is checked against the view.

## Advice

- `ui.md` or `_ui/` comes before `design.md` or `_design/`: it gives the
  structure of the screen, and the mockups are drawn from it.
- A follow-up by call suits the refresh of a page: a new dialog making
  the same call refreshes it too, with no change of the page. The path
  of an outcome suits what follows one event alone.
- `any answer or none` also takes the cases added later: it is for what does
  no harm, e.g. a refresh.
- `start` suits a component held on every page, which loads once.
- No outcome covers "all other cases": it would answer a case added later
  without anyone choosing it.
- A component held by several domains goes in a domain they depend on: the
  one whose data it shows, `common` when it shows none, or one of its own,
  e.g. `/widgets`. The top-level `ui.md` has
  only the components that its own sections alone hold: no domain may
  cite it.
- Such a component calls and runs nothing of a domain holding it, which would
  make a cycle: it receives its values by `Given:` and raises an event,
  and its holder makes the call.
- `_ui/README.md`, the map of a large UI, lists under `Sections:`
  the pages, under each the dialogs it opens, then the components.

A page and its dialog:

```
## Page Board

Route:
- `/boards/<id>`

View:
1. [title] The board's title of the last ./show/shown; empty before
   it.
2. [items] Its items, in order.
   1. [item] An item: its title.
      1. [rename] Button "Rename".
3. [message] Initially hidden.
4. [dialog] Dialog Rename, closed.

### show

On:
- arrival
- /boards/api/rename: renamed

Does:
- calls /boards/api/show-board

Outcomes:
- [unknown]
  - ./message shows "This board no longer exists."
- [shown]
  - ./title and ./items show its result

Failure:
- [offline]
  - ./message shows "The board cannot be shown now."

### rename-click

On:
- click on a ./rename

Does:
- opens ./dialog with its item

## Dialog Rename

Given:
- `item: /boards/model/item`

View:
1. [title] Text field for a title; initially the item's title.
2. [message] Initially hidden.
3. [save] Button "Save"; disabled while a call of ./save-click waits.
4. [cancel] Button "Cancel".

### save-click

On:
- click on ./save

Does:
- calls /boards/api/rename with `id` from `item`

Invalid:
- [title]
  - ./message shows "A title is not empty."

Outcomes:
- [unknown]
  - ./message shows "This item was deleted."
  - ./save disabled
- [owner]
  - ./message shows "This item is no longer yours."
  - ./save disabled
- [renamed]
  - closes

Failure:
- [offline]
  - ./message shows "No answer. Try again."

### cancel-click

On:
- click on ./cancel

Does:
- closes
```

The case `unauthenticated` of both calls is answered once, under
`Default outcomes:`. The board refreshes on `renamed`, whichever section
makes the call: it also refreshes when the person cancels
before the answer, which a refresh on `close of ./dialog` would miss.
