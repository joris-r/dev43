# ui.md

What a person sees and does: the pages, their elements, and the
events that change them or run an operation. It follows the rules of
[the interfaces](README.md#interfaces).

`ui.md` comes first among the interfaces: it gives the structure of
the screen, and the mockups of `_design/` are drawn from it.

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
- [<control>:<action>] <Changes, runs, opens, closes, goes to.>
- [<control>:<action>] Runs <operation> with:
  - `<input>`: <its source, when not by name>.
- [<control>:invalid-<input>] <What changes on the screen.>
- [<control>:<case>] <What changes on the screen.>
- [<control>:no-answer] <What changes on the screen.>
- [data:<case>] <What changes on the screen.>
- [<dialog>:close] <Changes, or runs.>
```

## Sections

- `## General` comes first, then one section per page, dialog or
  component, named after its kind, then its name: `Page <name>`,
  `Dialog <name>` or `Component <name>`.
- A page starts with `At <route>.`; a dialog or a component with
  `Given <values>.`, when it has values.
- A section has three parts, each only when needed:
  - its elements, a numbered tree in display order: top to bottom,
    then left to right; nesting follows the screen;
  - its rules on those elements, a bulleted list;
  - `Events:`, each event with what it changes.

## Elements

- An element is tagged when a mockup, a test, a rule or an event
  points at it. Its tag is unique in its section; an element cites
  another as `[<tag>]`.
- Every value shown is a field, a definition, a given value, or a
  result of an operation.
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
  - an action on a control, `[<control>:<action>]`: `click`, or
    `change` for a choice;
  - an outcome of a run, `[<control>:<outcome>]` for the control
    whose action ran it, or `[data:<outcome>]` for a run on arrival
    or by a timer;
  - a dialog closing, `[<dialog>:close]`, on the section holding it.
- An event does any of, in order:
  - changes elements of its section;
  - runs an operation: `Runs <operation>.`;
  - opens a dialog, given values;
  - closes its dialog;
  - goes to a page.
- An event changes only the elements it names. Every other element
  keeps what it shows, also while a run waits for its answer;
  undoing a change takes an event of its own.
- Arriving on a page or opening a dialog starts its elements from
  their initial values. Typing in a field changes only that field.
- An event changes only what is on display. A condition on the
  model, a change of it, or a computed input belongs to an operation.

## Running an operation

- An input takes, by its name, an element, a given value or a value
  of the route, or else what `## General` gives. Any other input is
  listed under `Runs … with:`, one per line, `` `<input>`: <source>``,
  in place of `## General`.
- Each case of the operation has its outcome event, also when two say
  the same, unless `## General` answers it.
- Two outcomes are not cases, and their tags are reserved:
  - `invalid-<input>`: the source of that input holds a value not of
    its type, e.g. a text field for a `/model/login`; the operation
    does not run. The inputs are checked in the order of `Inputs:`,
    and the first that fails gives the event. It is required for
    every input whose source can hold a value outside its type.
  - `no-answer`: the run gets no answer, e.g. a network failure or
    no answer within a delay. It is required for every run that
    crosses a network, as `technical.md` says.
- The outcome tags of a run are exactly its case tags, `no-answer`,
  and `invalid-<input>` for inputs of the operation.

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
- A large UI is a folder `_ui/` in place of `ui.md`: one file per
  section, named after it, `general.md` included; its `#` title is
  the section's name. The paths stay those of `ui.md`:
  `/ui/page-day/grid` for `_ui/page-day.md`.
- `_ui/README.md` is the map: the pages, under each the dialogs it
  opens, then the components.
