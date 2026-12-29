# Writing ui.md

Follow also Interfaces, in [SKILL.md](SKILL.md).

## Logic

The screen is a tree of elements, and events that change them, call another
part or run an operation of their own. An element either follows something,
and is then always up to date, or keeps its value until an event changes it.

What is said here of a call holds for a run too, but that a run is answered
at once, always.

The UI is event-driven:

- An event acts at once: it changes elements and sends its call, and
  nothing waits for the answer.
- The answer is a step of its own: its outcome changes the section
  that sent the call, if still on display, and its follow-ups fire in
  any case.
- Answers arrive in any order, and a second click sends a second call.
- `the last ./show/result` is the last answer to arrive. Where another
  order matters, the section says how, with its own elements and
  events.
- After no answer, the person tries again: the second call may find the
  change of the first.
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
- `<input>`: <what every call or run gives it, e.g. the board of the
  route>.

Rules:
- [<tag>] <Rule on every section.>

Default outcomes:
- [<case>] <Outcome of a case several operations share, for every section.>

Default failure:
- [<tag>]
  - ./message shows <what failed>
- [<failure of the call>]
  - ./message shows <what is not available>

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
3. [<tag>] Button "<label>"; disabled while a call of ./<tag>-click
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
- <call>: <case>, <case>
- <call>: any answer or none
- message <path of a send>

Does:
- calls <call of an api.md>

Outcomes:
- [<case>]
  - <change>

### <control>-<action>

On:
- <action> on ./<control>

Does:
- calls <call> with `<input>` from <source>, `<input>` from <source>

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

Failure:
- [<tag>]
  - <change>
- [<failure of the call>]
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
- Each value shown says where it comes from: a given value, a value of the
  route, a result of an operation, another element, a definition of those, or
  something else the page has at hand, e.g. the name of the chosen file. A
  value of the state comes from the result of an operation. It has a value
  whenever its
  element is shown: say what is shown when there is none, e.g. for the
  borrower of a tool nobody has.

Events:

- Each event is a `###` after the clauses of its section, a `##` in `_ui/`.
  Its heading is the last segment of its path, without `!`: the control
  then the action, `### save-click`, or what it does, `### show`. A test
  cites its path, also when it has no outcome.
- A trigger is usually `arrival`, `start`, `every <duration>`,
  `<action> on ./<control>`, `<event> from ./<dialog or component>`,
  `close of ./<dialog>`, or a follow-up:
  - the path of an outcome, to follow that event alone;
  - a call and the cases that count, whichever section of the same
    instance, e.g. the same tab, sent it, `/api/rename: renamed`, to refresh
    what it changes; an operation of its own part, the same way;
  - `any answer or none`, which also takes the cases added later, when the
    event does no harm.

  An event never follows the call it makes: each answer would send it
  again. A message from another part is `message /outbound/day-changed`, by
  the path of its send. Any other occurrence the page can notice is in plain
  words: `Ctrl+S, wherever the focus is`, `the network comes back`. The
  script does not check these: write an action on an element with its `./`.
- An event, in order, usually: changes elements of its section, makes at most
  one call, `calls <call>`, or one run, `runs <operation>`, raises an event
  to the section holding it
  (`raises submit with ./login`), opens a dialog, closes its own
  (`closes`) or one it holds (`closes ./<dialog>`), goes to a page:
  `goes to Page <name>` in the same document; `goes to <path of the page>`
  in another; `` goes to `<route>` `` when this domain may not cite it, or
  when several pages share the route. What the page receives follows, and
  what each `<value>` of the route stands for.
  Any other effect a test can observe is in plain words, there or in an
  outcome: ``saves the file `members.csv`, containing the rows of ./members``.
  It stands for no call, no run and no change of the state.
  These items have no final punctuation.
- An item may have a condition on what the display shows or was given, read
  before the event changes anything: `closes if ./title is empty`, then
  `./title empty otherwise`. A condition on the state is an operation's.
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
- When the server renders the pages, each one loaded is a new instance: no
  follow-up, `the last …` nor `across pages` reaches it from the former. What
  it must know comes by its route, or from the state of the browser or of the
  server.
- A component in a hidden element lives on: it keeps its values, and its
  timers and follow-ups fire. Its `arrival` is the one of its holder, not
  the moment it is shown.

Calls and runs:

- An event calls the `api.md` of another part, and runs an operation of its
  own part. With one part, it only runs.
- It gives each input that the call does not give itself: a page has neither
  the session nor the clock of the server to give.
- An input is taken by its name from an element, a given value, the route or
  the trigger's values, or else from `Default inputs:`. Any other is bound
  by `with`, which replaces the default; its source may be a fetch of
  `outbound.md`.
- The outcomes follow three clauses, each when needed:
  - `Invalid:`, one per input whose source can hold a value not of its
    type, e.g. a text field, tagged with the input's name. They are
    checked in the order of the operation's inputs; the first that
    fails answers, and nothing is sent. Then one per condition on the
    inputs that no guard accepts, e.g. `` [by-zero] When `b` is 0: ``, its
    tag neither an input nor a case; the first that holds answers. They
    are numbered when there are several. A value of a call that the page
    cannot check, e.g. the content of a file, has none: the `Invalid:` of the
    `api.md` refuses it, before any fetch, and `Failure:` answers.
  - `Outcomes:`, exactly the cases, but for those a default answers. A case
    that cannot happen is `[!<case>]`, its one item `nothing: <why>`.
  - `Failure:`, one outcome, its tag chosen by the project, for every
    call, unless `Default failure:` answers it; for a run, only when an
    input comes from a fetch. It says that the answer is not known, never
    that nothing was done. It covers a call that `api.md` refuses, or whose
    fetch fails there; to tell one apart, another outcome has the tag of the
    item of `Invalid:`, or of the `Failure:` of the call in `api.md` or the
    `Default failure:` there, and may say that nothing was done.
    `Default failure:` of `ui.md` may hold one per failure or refusal of its calls. An
    event replaces the default one by one: the general outcome by its own,
    whatever their tags, each other by the same tag;
    what it does not write, the default says. When a channel says that the
    answer comes with the page, or with the answer it follows, for every
    trigger of the event, it is `[!<tag>]`, `nothing: the answer comes with
    the page`, in place of the general default, with the outcome of the
    failure beside it, its own or a default, when the call has a fetch, and
    of each refusal the page may meet. With another trigger, e.g. a timer, it is
    written as usual.
- A default outcome does the same for every call, its text included, and the
  elements it names, e.g. `./message`, are in every section holding such a
  call. It is cited per call: `./<event>/<tag>`.
- Every case is named: no outcome stands for "all other cases".
- An outcome calls and runs nothing: a follow-up does.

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

- A dialog that must close its holder once its call succeeds raises an
  event, `raises done`, then `closes`; the holder closes on
  `done from ./<dialog>`. A follow-up would also close a holder opened
  again since. If the dialog can be dismissed before the answer, the
  holder also reloads on a follow-up of the success.
- A control that must act once says so: `disabled while a call of
  ./save-click waits`.
- A page that must refresh after a call of its dialog follows the call,
  not the dialog's closing: a new dialog making it then refreshes it too.
- A shared component that would use a domain holding it makes a cycle: it
  receives its values by `Given:` and `raises` an event, and its holder
  makes the call.
- A component that must load its data only once shown follows the outcome
  that shows it, not `arrival`.
