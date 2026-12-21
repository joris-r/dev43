# Writing ui.md

Follow also Interfaces, in [SKILL.md](SKILL.md).

## Logic

The screen is a tree of elements, and events that change them or run an
operation. An element either follows something, and is then always up to
date, or keeps its value until an event changes it. So one can tell what
is on display at any moment, also while a run waits for its answer.

Write what a person can see and do, in display order, then every event
with every way it can end. Leave the look to the design. The mockups are
drawn from this document, not the reverse.

## Form

```
Inputs:
- `<input>`: <what every run gives it, e.g. the visitor of this
  browser>.

Outcomes:
- [<case>] <Outcome of an inherited case, for every section.>

## Page <name>

Route:
- `<route>`

Text:
- /contents/<text>

View:
1. [<tag>] <Element>: <what it shows>; initially <its value>.
   1. [<tag>] <Element inside it.>
2. [<tag>] <Element>: <what it follows>, e.g. the day of the last
   ./show/day.
3. [<tag>] Button "<label>".
4. [<tag>] Dialog <name>, closed.

Statements:
- [<tag>] <Rule on those elements.>

Events:
- [<tag>] On any of:
  - arrival
  - close of ./<dialog>

  Does:
  - runs <operation>

  Outcomes:
  - [<case>]
    - <change>

  No answer:
  - [<tag>]
    - <change>

- [<control>-<action>] On <action> on ./<control>:
  - runs <operation> with `<input>` from <source>, `<input>` from
    <source>

  Invalid:
  - [<input>]
    - <change>

  Outcomes:
  - [<case>]
    - <change>

  No answer:
  - [<tag>]
    - <change>
```

A section is a `Page`, a `Dialog` or a `Component`, a part several
sections hold. A dialog or a component has `Given:`, the values it
receives, in place of `Route:`, when it has some.

## Constraints

Elements:

- An element has a tag when a test, a rule or an event points at it. It
  is cited as `./<tag>`, also when nested. Elements and events share the
  tags of their section.
- Each states its initial value, or what it follows, `across pages` when
  it does. The element holding a component names it, with its values.
- The title of the document, when the human cares, is the first element
  of its page.
- Each value shown is a given value, a value of the route, a result of
  an operation, or a definition of those.

Events:

- A trigger is `arrival`, `start`, `every <duration>`,
  `<action> on ./<control>`, `<event> from ./<component>`,
  `close of ./<dialog>`, or an outcome by its path: a follow-up.
- `Does:` follows only `On any of:`. After `On <trigger>:`, the items
  come directly.
- An event, in order: changes elements of its section, runs an
  operation, raises an event to the section holding its component
  (`raises submit with ./login`), opens a dialog, closes its own, goes to
  a page. These items have no final punctuation.
- It changes only what is on display, and only the elements it names.
  Undoing a change takes an event of its own.
- An event of a control is tagged by the control then the action,
  `[save-click]`; another by what it does, `[show]`.

Runs:

- An input is taken by its name from an element, a given value, the
  route, the trigger's values, or `Inputs:` of the anonymous section.
  Any other is bound by `with`; its source may be a fetch of
  `outbound.md`.
- The outcomes follow three clauses, in order, each when needed:
  - `Invalid:`, one per input whose source can hold a value not of its
    type, e.g. a text field, tagged with the input's name. They are
    checked in the order of the operation's inputs; the first that
    fails answers, and nothing runs.
  - `Outcomes:`, exactly the cases, tagged with the case's tag.
  - `No answer:`, one outcome, its tag chosen by the project, for every
    run that crosses a network, as `technical.md` says.
- An outcome runs no operation: a follow-up does.

Place: one `ui.md` per domain, or one at the top level, as the project
chooses; a component held across domains is in the top-level one. The
`README.md` of `_ui/` lists the pages, under each its dialogs, then the
components.
