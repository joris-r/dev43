# ui.md

What a person sees and does: the pages, their elements, and the
events that change them or run an operation. It follows the rules of
[the interfaces](README.md#interfaces).

`ui.md` or `_ui/` comes before `design.md` or `_design/`: it gives the
structure of the screen, and the mockups are drawn from it.

## Skeleton

```
Inputs:
- `<input>`: <what every run gives it, e.g. the visitor of this
  browser>.

Statements:
- [<tag>] <A mapping by type, e.g. what a value kept by the browser
  that is not of its type is read as.>

Outcomes:
- [<case>] <Outcome of an inherited case, for every page.>

## Page <name>

Route:
- `<route>`

Text:
- /contents/<text>

View:
1. [<tag>] <Element>: <what it shows>; initially <its value>.
   1. [<tag>] <Element inside it.>
2. [<tag>] <Element>: <what it follows>, <if not always>.
3. [<tag>] <Control> "<label>".
4. [<tag>] Dialog <name> or Component <name>, closed.
5. [<tag>] <Element>: text /contents/<text>.

Statements:
- [<tag>] <Rule on those elements.>

Events:
- [<tag>] On arrival:
  - <change, or run>

- [<control>-<action>] On <action> on ./<control>:
  - runs <operation> with `<input>` from <source>

  Outcomes:
  - [invalid-<input>]
    - <change>
  - [<case>]
    - <change>
  - [no-answer]
    - <change>

- [<tag>] On any of:
  - arrival
  - start
  - every <duration>
  - close of ./<dialog>
  - <outcome>

  Does:
  - <change, or run>
```

## Sections

- The anonymous section, when needed, holds `Inputs:`, `Statements:`
  and `Outcomes:`, in this order. Then one section per page, dialog
  or component, named after its kind, then its name: `Page <name>`,
  `Dialog <name>` or `Component <name>`.
- A page starts with `Route:`; a dialog or a component with `Given:`,
  its values, when it has some.
- Its clauses are in this order, each only when needed: `Route:` or
  `Given:`, `Text:`, `View:`, `Statements:`, `Events:`.
- `View:` holds its elements, `Statements:` the rules on them,
  `Events:` its events. Elements and events share the tags of their
  section: a path is `./<tag>` for an element or an event,
  `./<event>/<outcome>` for an outcome.

## View

An element follows something, or keeps its value until an event changes
it: so what is on display is known at any moment, also while a run waits
for its answer.

- The elements are a numbered tree in display order: top to bottom,
  then left to right; nesting follows the screen. The rules on them
  are under `Statements:`, a bulleted list.
- An element is tagged when a test, a rule or an event points at
  it. Its tag is unique in its section, and its path is `./<tag>`,
  also when nested.
- Every value shown is a given value, a value of the route, a result
  of an operation, or a definition of those.
- A page's document title, when the human cares, is its first
  element.
- An element states one of:
  - its initial value, e.g. `initially empty`, `initially hidden`;
  - what it follows, always up to date: its data, the clock or
    another element, e.g. `if not started`, `the day of the last
    ./show/day`; across pages when it says so, e.g. `the track of
    the last /ui/page-album/play-click/playing, across pages`.
- A component is a part held by several sections, e.g. a header. The
  element holding it names it, with its values.

## Events

- An event's tag is the tag of its control then its action when an
  action on a control triggers it, e.g. `[save-click]`,
  `[title-escape]`, and else names what it does, e.g. `[show]`.
- An event states its trigger on its line, `On <trigger>:`, then
  what it does, one item each. With several triggers, it says
  `On any of:`, one item each, then `Does:` before what it does.
- A trigger is one of:
  - `arrival`: arrival on the page, directly by its route or from
    another page;
  - `start`: the first arrival of a run of the UI, e.g. opening it
    in a browser tab or reloading it; it fires once per run, in every
    section then on display, e.g. for a component held on every page
    to load once;
  - `every <duration>`: a timer;
  - an action on a control, `<action> on <element>`, named by the
    project, e.g. `click on ./save`, `change of ./from`,
    `escape on ./dialog`;
  - an event a component raises, `<event> from <element>`, the
    element holding the component, e.g. `submit from ./form`;
  - a dialog closing, `close of <element>`, the element holding the
    dialog;
  - a follow-up, an outcome by its path, e.g.
    `./save-click/renamed` in its section,
    `/ui/dialog-rename/save-click/renamed` in another.
- An event does any of, in order:
  - changes elements of its section;
  - runs an operation: `runs <operation>`;
  - raises an event to the section holding its component, with
    values: `raises submit with ./login, ./password`;
  - opens a dialog, given values;
  - closes its dialog;
  - goes to a page.
- An item of what an event does carries no punctuation at its end.
- An event that runs an operation lists its outcomes after
  `Outcomes:`, each tagged, then what it does, one item each. An
  outcome's tag is unique under its event, and its path follows it:
  `./<event>/<outcome>`.
- An outcome runs no operation: a follow-up does.
- An event changes only the elements it names. Every other element
  keeps what it shows, also while a run waits for its answer;
  undoing a change takes an event of its own.
- Arriving on a page or opening a dialog starts its elements from
  their initial values. Typing in a field changes only that field.
- An event changes only what is on display. A condition on the
  model, a change of it, or a computed input belongs to an operation.
  An input read from what an element shows is not computed, e.g. the
  language a button is for.

## Running an operation

- An input takes, by its name, an element, a given value, a value of
  the route or a value its event raises, or else what `Inputs:` of
  the anonymous section gives. Any other input is bound in the run,
  `runs <operation> with `<input>` from <source>`, the inputs
  separated by commas, in place of `Inputs:`. A source may be a fetch of `outbound.md`.
- Each case of the operation has its outcome, also when two say the
  same, unless `Outcomes:` of the anonymous section answers it.
- Two outcomes are not cases, and their tags are reserved:
  - `invalid-<input>`: the source of that input holds a value not of
    its type, e.g. a text field for a `/model/login`; the operation
    does not run. The inputs are checked in the order of `Inputs:`,
    and the first that fails gives the outcome. It is required for
    every input whose source can hold a value outside its type.
  - `no-answer`: the run gets no answer naming a case, e.g. a network
    failure, a server error, a failed fetch, or no answer within a
    delay. It is required for every run that crosses a network, as
    [technical.md](technical.md#where-the-operations-run) says.
- The outcome tags of a run are exactly its case tags, `no-answer`,
  and `invalid-<input>` for inputs of the operation.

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

Events:
- [show] On any of:
  - arrival
  - close of ./dialog

  Does:
  - runs /boards/operations/show-board

  Outcomes:
  - [unknown]
    - ./message shows "This board no longer exists."
  - [shown]
    - ./title and ./items show its result
  - [no-answer]
    - ./message shows "The board cannot be shown now."

- [rename-click] On click on a ./rename:
  - opens ./dialog with its item

## Dialog Rename

Given:
- `item: /boards/model/item`

View:
1. [title] Text field for a title; initially the item's title.
2. [message] Initially hidden.
3. [save] Button "Save".
4. [cancel] Button "Cancel".

Events:
- [save-click] On click on ./save:
  - runs /boards/operations/rename with `id` from `item`

  Outcomes:
  - [invalid-title]
    - ./message shows "A title is not empty."
  - [unknown]
    - ./message shows "This item was deleted."
    - ./save disabled
  - [owner]
    - ./message shows "This item is no longer yours."
    - ./save disabled
  - [renamed]
    - closes
  - [no-answer]
    - ./message shows "Not saved, try again."

- [cancel-click] On click on ./cancel:
  - closes
```

The case `unauthenticated` of both runs is answered once, under
`Outcomes:` of the anonymous section.

## Where the UI lives

- The project chooses: one `ui.md` per domain when its domains have
  screens of their own, or one top-level `ui.md`. A component held
  across domains goes in the top-level one.
- `_ui/README.md`, the map of a large UI, lists under `Sections:`
  the pages, under each the dialogs it opens, then the components.
