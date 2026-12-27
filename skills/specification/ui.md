# Writing ui.md

Follow also Interfaces, in [SKILL.md](SKILL.md).

## Logic

The screen is a tree of elements, and events that change them or run an
operation. An element either follows something, and is then always up to
date, or keeps its value until an event changes it.

The UI is event-driven:

- An event acts at once: it changes elements and sends its run, and
  nothing waits for the answer.
- The answer is a step of its own: its outcome changes the section
  that sent the run, if still on display, and its follow-ups fire in
  any case.
- Answers arrive in any order, and a second click sends a second run.
- `the last ./show/result` is the last answer to arrive. Where another
  order matters, the section says how, with its own elements and
  events.
- A page arrived on again or a dialog opened again is a new display: a
  late answer sent from the earlier one changes nothing in it.

Write what a person can see and do, in display order, then every event
with every way it can end. Leave the look to the design. The mockups are
drawn from this document, not the reverse.

## Form

```
Part:
- /common/technical/<part>

Default inputs:
- `<input>`: <what every run gives it, e.g. the visitor of this
  browser>.

Rules:
- [<tag>] <Rule on every section.>

Default outcomes:
- [<case>] <Outcome of a case several operations share, for every section.>

Default no answer:
- [<tag>]
  - ./message shows <what failed>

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
3. [<tag>] Button "<label>"; disabled while a run of ./<tag>-click
   waits.
4. [<tag>] Dialog <name>, closed.
5. [message] Message; initially hidden.

Rules:
- [<tag>] <Rule on those elements.>

### <what it does>

On:
- arrival
- close of ./<dialog>
- <event> from ./<dialog or component>
- <operation>: <case>, <case>
- <operation>: any answer or none

Does:
- runs <operation>

Outcomes:
- [<case>]
  - <change>

### <control>-<action>

On:
- <action> on ./<control>

Does:
- runs <operation> with `<input>` from <source>, `<input>` from <source>

Invalid:
1. [<input>]
   - <change>
2. [<tag>] When <condition on the inputs>:
   - <change>

Outcomes:
- [<case>], [<case>]
  - <change>
  - closes ./<dialog>
- [!<case>]
  - nothing: <why it cannot happen>

No answer:
- [<tag>]
  - <change>
```

A section is a `Page`, a `Dialog` or a `Component`, a part several
sections hold. A dialog or a component has `Given:`, the values it
receives, in place of `Route:`, when it has some: a dialog's are taken
when it opens, a component's stay up to date. A held section never
cites its holder's elements. A holder may read the values it gave to an
open dialog, `the <value> given to ./<dialog>, none when it is closed`,
but learns what the person does in it only through `raises`.

## Constraints

Elements:

- An element has a tag when a test, a rule or an event points at it. It
  is cited as `./<tag>`, also when nested. An event does not take the tag
  of an element or a rule of its section.
- Each states its initial value, or what it follows, `across pages` when
  it does. The element holding a component names it, with its values.
- An element is shown at first, or `initially hidden`. It is visible when
  it and every element holding it are shown. `View:` alone gives its
  place.
- An area whose content changes holds each content as a child,
  `initially empty` when they all start hidden.
- The title of the document, when the human cares, is the first element
  of its page.
- Each value shown is a given value, a value of the route, a result of
  an operation, or a definition of those. It has a value whenever its
  element is shown: say what is shown when there is none, e.g. for the
  borrower of a tool nobody has.

Events:

- Each event is a `###` after the clauses of its section, a `##` in `_ui/`.
  Its heading is the last segment of its path, without `!`: the control
  then the action, `### save-click`, or what it does, `### show`. A test
  cites its path, also when it has no outcome.
- A trigger is `arrival`, `start`, `every <duration>`,
  `<action> on ./<control>`, `<event> from ./<dialog or component>`,
  `close of ./<dialog>`, or a follow-up:
  - the path of an outcome, to follow that event alone;
  - an operation and the cases that count, whichever section of the same UI
    runs it, `/operations/rename: renamed`, to refresh what it changes;
  - `any answer or none`, which also takes the cases added later, when the
    event does no harm.

  An event never follows the operation it runs: each answer would send it
  again.
- An event, in order: changes elements of its section, runs at most
  one operation, raises an event to the section holding it
  (`raises submit with ./login`), opens a dialog, closes its own
  (`closes`) or one it holds (`closes ./<dialog>`), goes to a page:
  `goes to Page <name>` in the same document; `goes to <path of the page>`
  in another; `` goes to `<route>` `` when this domain may not cite it, or
  when several pages share the route. What the page receives follows, and
  what each `<value>` of the route stands for.
  These items have no final punctuation.
- Opening a dialog or arriving on a page starts its elements from
  their initial values. Opening a dialog already open replaces it, without
  a `close of`.
- A change is one of:
  - `./message shows <value>`: gives the value, and shows the element;
  - `./login shown`, `./login hidden`: the value stays;
  - `./content shows only ./list if it holds an item, ./none otherwise,
    ./name`: shows these children, directly under `./content`, and hides
    its others; their values stay. Never `shows ./<element>` without
    `only`;
  - another state, e.g. `./title empty`, `./save disabled`. An area
    `empty` has its children hidden, their values kept.
- It changes only what is on display, and only the elements it names, or
  that its `shows only` hides. Undoing a change takes an event of its own.
- A component in a hidden element lives on: it keeps its values, and its
  timers and follow-ups fire. Its `arrival` is the one of its holder, not
  the moment it is shown.

Runs:

- An input is taken by its name from an element, a given value, the route or
  the trigger's values, or else from `Default inputs:`. Any other is bound
  by `with`, which replaces the default; its source may be a fetch of
  `outbound.md`.
- The outcomes follow three clauses, each when needed:
  - `Invalid:`, one per input whose source can hold a value not of its
    type, e.g. a text field, tagged with the input's name. They are
    checked in the order of the operation's inputs; the first that
    fails answers, and nothing runs. Then one per condition on the
    inputs that no guard accepts, e.g. `` [by-zero] When `b` is 0: ``, its
    tag neither an input nor a case; the first that holds answers. They
    are numbered when there are several.
  - `Outcomes:`, exactly the cases, but for those a default answers. A case
    that cannot happen is `[!<case>]`, its one item `nothing: <why>`.
  - `No answer:`, one outcome, its tag chosen by the project, for every
    run whose operation runs on another part, as `technical.md` says, or
    of a page the server renders, unless `Default no answer:` answers it.
- A default outcome does the same for every run, its text included, and the
  elements it names, e.g. `./message`, are in every section holding such a
  run. It is cited per run: `./<event>/<tag>`.
- Every case is named: no outcome stands for "all other cases".
- An outcome runs no operation: a follow-up does.

Place: one `ui.md` per domain, or one at the top level, as the project
chooses; with several interfaces, one document each, e.g. `ui-admin.md`.
What holds for the UI of every domain is in the anonymous section of
`common/ui.md`. A component held by several domains is in a domain they
depend on: the one whose data it shows, `common` when it shows none, or one
of its own, e.g. `/widgets`. The
top-level `ui.md` has only the components that its own sections alone
hold. The `README.md` of `_ui/` lists the pages, under each its dialogs,
then the components.

## Advice

- A dialog that must close its holder once its run succeeds raises an
  event, `raises done`, then `closes`; the holder closes on
  `done from ./<dialog>`. A follow-up would also close a holder opened
  again since. If the dialog can be dismissed before the answer, the
  holder also reloads on a follow-up of the success.
- A control that must run once says so: `disabled while a run of
  ./save-click waits`.
- A page that must refresh after a run of its dialog follows the operation,
  not the dialog's closing: a new dialog running it then refreshes it too.
- A shared component that would run an operation of a domain holding it
  makes a cycle: it receives its values by `Given:` and `raises` an
  event, and its holder runs the operation.
- A component that must load its data only once shown follows the outcome
  that shows it, not `arrival`.
