# ui.md

What a person sees and does: the pages, their elements, and the
events that change them or run an operation. It follows the rules of
[the interfaces](README.md#interfaces).

`ui.md` or `_ui/` comes before `design.md` or `_design/`: it gives the
structure of the screen, and the mockups are drawn from it.

## Skeleton

```
## General

- `<input>`: <what every run gives it, e.g. the visitor of this
  browser>.
- [<tag>] <A mapping by type, e.g. what a value kept by the browser
  that is not of its type is read as.>
- [<case>] <Outcome of an inherited case, for every page.>

## Page <name>

At `<route>`.

1. [<tag>] <Element>: <what it shows>; initially <its value>.
   1. [<tag>] <Element inside it.>
2. [<tag>] <Element>: <what it follows>, <if not always>.
3. [<tag>] <Control> "<label>".
4. [<tag>] Dialog <name> or Component <name>, closed.

- [<tag>] <Rule on those elements.>

Events:
- [arrive] <Changes, or runs, on arrival.>
- [<tag>] Every <duration>: <changes, or runs>.
- [<tag>] After <event>: <changes, or runs>.
- [<control>:<action>] <Changes, runs, opens, closes, goes to.>
- [<control>:<action>] Runs <operation> with:
  - `<input>`: <its source, when not by name>.
- [<control>:invalid-<input>] <What changes on the screen.>
- [<control>:<case>] <What changes on the screen.>
- [<control>:no-answer] <What changes on the screen.>
- [data:<case>] <What changes on the screen.>
- [<tag>:<case>] <What changes on the screen.>
- [<dialog>:close] <Changes, or runs.>
```

## Sections

- `## General` comes first, then one section per page, dialog or
  component, named after its kind, then its name: `Page <name>`,
  `Dialog <name>` or `Component <name>`.
- A page starts with `At <route>.`; a dialog or a component with
  `Given <values>.`, when it has values.
- A component that stays on screen from page to page, e.g. a header,
  then says `Kept across pages.`: it keeps what it shows when its page
  changes, and its `[arrive]` is its first display.
- A section has three parts, each only when needed:
  - its elements, a numbered tree in display order: top to bottom,
    then left to right; nesting follows the screen;
  - its rules on those elements, a bulleted list;
  - `Events:`, each event with what it changes.

## Elements

- An element is tagged when a mockup, a test, a rule or an event
  points at it. Its tag is unique in its section; an element cites
  another as `[<tag>]`.
- Every value shown is a given value, a value of the route, a result
  of an operation, or a definition of those.
- A page's document title, when the human cares, is its first
  element.
- An element states one of:
  - its initial value, e.g. `initially empty`, `initially hidden`;
  - what it follows, always up to date: its data, the clock or
    another element, e.g. `if not started`, `the day of the last
    [data:day]`.
- A component is a part held by several sections, e.g. a header. The
  element holding it names it, with its values.

## Events

- An event is one of:
  - `[arrive]`: arrival on the page, directly by its route or from
    another page;
  - a timer, tagged, `Every <duration>:`;
  - a follow-up, tagged, `After <event>: <changes, or runs>.`, or
    `<Changes, or runs> after any of:` with the events as items: an
    event of its section cited as `[<tag>]`, one of another section
    by its path, e.g. `/ui/dialog-rename/save:renamed`;
  - an action on a control, `[<control>:<action>]`, named by the
    project, e.g. `click`, `change` for a choice, `escape` for a key;
  - an event a component raises, `[<element>:<event>]`, on the
    section holding it, `<element>` the element holding the
    component;
  - an outcome of a run, tagged by the event that ran it:
    `[<control>:<outcome>]` for an action, `[<tag>:<outcome>]` for a
    timer or a follow-up, `[data:<outcome>]` for arrival or a dialog
    closing;
  - a dialog closing, `[<dialog>:close]`, on the section holding it.
- An event does any of, in order:
  - changes elements of its section;
  - runs an operation: `Runs <operation>.`;
  - raises an event to the section holding its component, with
    values: `Raises submit with [login], [password].`;
  - opens a dialog, given values;
  - closes its dialog;
  - goes to a page.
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
  the route or a value its event raises, or else what `## General`
  gives. Any other input is listed under `Runs … with:`, one per
  line, `` `<input>`: <source>``, in place of `## General`.
- Each case of the operation has its outcome event, also when two say
  the same, unless `## General` answers it.
- Two outcomes are not cases, and their tags are reserved:
  - `invalid-<input>`: the source of that input holds a value not of
    its type, e.g. a text field for a `/model/login`; the operation
    does not run. The inputs are checked in the order of `Inputs:`,
    and the first that fails gives the event. It is required for
    every input whose source can hold a value outside its type.
  - `no-answer`: the run gets no answer naming a case, e.g. a network
    failure, a server error, or no answer within a delay. It is
    required for every run that crosses a network, as `technical.md`
    says.
- The outcome tags of a run are exactly its case tags, `no-answer`,
  and `invalid-<input>` for inputs of the operation.
- Arrival and a dialog closing run the same operation: their
  outcomes share `data:`.

A page and its dialog:

```
## Page Board

At `/boards/<id>`.

1. [title] The board's title of the last [data:shown]; empty before
   it.
2. [items] Its items, in order.
   1. [item] An item: its title.
      1. [rename] Button "Rename".
3. [dialog] Dialog Rename, closed.

Events:
- [arrive] Runs /boards/operations/show-board.
- [data:unknown] [title] shows "This board no longer exists."
- [data:shown] [title] and [items] show its result.
- [data:no-answer] [title] shows "The board cannot be shown now."
- [rename:click] Opens [dialog] with the item.
- [dialog:close] Runs /boards/operations/show-board.

## Dialog Rename

Given `item: /boards/model/item`.

1. [title] Text field for a title; initially the item's title.
2. [message] Initially hidden.
3. [save] Button "Save".
4. [cancel] Button "Cancel".

Events:
- [save:click] Runs /boards/operations/rename with:
  - `id`: `item`.
- [save:invalid-title] [message] shows "A title is not empty."
- [save:unknown] [message] shows "This item was deleted."; [save]
  disabled.
- [save:owner] [message] shows "This item is no longer yours.";
  [save] disabled.
- [save:renamed] Closes.
- [save:no-answer] [message] shows "Not saved, try again."
- [cancel:click] Closes.
```

The case `[unauthenticated]` of both runs is answered once, under
`## General`.

## Where the UI lives

- The project chooses: one `ui.md` per domain when its domains have
  screens of their own, or one top-level `ui.md`. A component held
  across domains goes in the top-level one.
- `_ui/README.md`, the map of a large UI, lists the pages, under each
  the dialogs it opens, then the components.
