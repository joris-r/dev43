---
name: specification
description: Dev43 Specification phase, the first phase of each increment. Use when the plan of the increment reaches the Specification phase. Produces the change of the specification, in docs/ or in docs_future/<feature>/.
---

# Specification

Load `dev43:core` first if it is not loaded.

Goal: a change of the specification for one increment, closed and
minimal, approved by the human: in `docs/`, or in `docs_future/<feature>/` for
the `future` shape.

## Exploration

1. The plan set the scope. On a return from a later phase, keep the
   slug and amend the existing change. If the plan no longer fits,
   propose another (see `dev43:planning`).
2. Read the relevant parts of `docs/` and `docs_future/`, the code and
   tests, and the earlier decisions on the topic
   (`git log --grep=<keyword>`). Search the web or documents when the
   topic needs it.
3. Approach the subject gradually: the model first, then the
   operations, then the UI, then technical decisions if any.
4. Surface decisions. Keep to the subject of the plan: a subject
   that comes up beyond it is proposed as a backlog entry, and a
   scope that looks too big goes back to the plan.
5. Agree with the human on the name of a new domain, document or
   type.
6. Once the model and the operations of the change are agreed,
   compare the change with `security.md`. A new asset, actor, entry
   point or boundary brings the threats you propose, derived from the
   model and the operations; the catalogs of the field (STRIDE, OWASP)
   are for you to search with, never to copy. The human rules on
   each: mitigated or accepted. Ask in plain words: what an attacker
   gains, how likely it is, what the mitigation costs. `security.md`
   keeps only the decision.
7. If a point needs evidence, or the human wants to see something
   first, build a throwaway preview outside the repo (e.g. in a
   `git worktree`). Delete it when Exploration ends: it never enters a
   commit, and the real code comes in its phase.

An increment of a feature has its decisions settled by the future
specification: raise only what moving it into `docs/` reveals.

On the first increment of a project, or when the increment changes
the project's purpose, stack or conventions, read
[framing.md](framing.md), next to this skill, and follow it too. When the Shape is `specify-existing`, read
[existing.md](existing.md) and follow it too.

One point per message; raise only what you cannot settle with
confidence, and settle the rest yourself in Production (see
`dev43:core`, Working with the human).

When you have nothing left to raise, propose to end Exploration.

## Production

Work without interrupting. By shape:

- Most shapes: edit `docs/` in place. Rewrite the affected passages so
  they read as one document, and keep it minimal. Fix the patches of
  the features the change breaks, as [overlap] lists them (see
  [future.md](future.md)).
- An increment of a feature: `check.py integrate <feature>` applies
  its patch to `docs/` and deletes it; resolve any conflict marker or
  `.rej` file, keeping the decisions of both sides. In the outline,
  replace the increment's text by `<Name> done`, so that the numbers
  of the increments stay stable; an increment without a patch only
  does that. The last increment deletes `docs_future/<feature>/`,
  moving any open lesson and the points kept for the human to
  `docs_future/BACKLOG.md`.
- `future`: write or update `docs_future/<feature>/`, in the form of
  [future.md](future.md); or delete it, for an abandoned feature.

Follow the specification rules of `dev43:core`: closed, then minimal,
no reasons, a tag on every statement of behavior. Mark the choices you
are unsure of.

Run the Verification checks and fix what fails. Then hand over with
the check results and the list of marks, with one line on each saying
why; or, where Verification has no gate, make the exit commit. In the
last phase, hand over for the final review instead (see `dev43:core`,
Final review).

## Layout

The form shared by every document is in `dev43:core`, Specification.

- Documents, each only when needed; `technical.md` and `security.md`
  always. What each holds, and what its tags mark:
  - `README.md`: the index of the documents; no tags;
  - `overview.md`: the purpose, the non-goals; no tags;
  - `technical.md`: the stack, the conventions, the test levels;
    untagged, except a rule checked in review and not by a test,
    tagged `!`, e.g. `[!atomic]`;
  - `security.md`: the threat model; tags for threats;
  - `performance.md`, optional: sizes and points; tags for points;
  - `model.md`: all the data, types, invariants; tags for invariants
    and definitions;
  - `operations.md`: guards, effects, results; tags for cases and
    definitions;
  - `ui.md` or `_ui/`: the elements of each page, and the events that
    change them; tags for elements and events;
  - `api.md`: calls into the software; tags for answers;
  - `outbound.md`: calls the software makes; tags for channels;
  - `contents.md`: authored texts; no tags;
  - `design.md`, `_design/`: look rules, mockups; no tags;
  - `scenarios.md` or `_scenarios/`: documented end-to-end tests; tags
    by section.
- `overview.md`: a capability the software lacks is a non-goal.
- `technical.md`: the test and quality policy names the test levels
  and what each can observe, nothing more.
- The scenarios are in `scenarios.md` or in `_scenarios/`, never
  both: the functional tests, the ones the human controls. Each
  scenario is one end-to-end test.
- A folder of one kind of document starts with `_`; a domain folder
  does not. `_scenarios/` holds several files, grouped as the project
  likes, one `##` section per scenario; its paths drop the `_`:
  `/scenarios/checkout/<scenario>`.
- A UI component shared across domains goes at the top level; each
  screen that uses it places it.
- `model.md`: its own subsection, below.
- `operations.md`: every way the state is read or changed.
  - `## General`: the statements that apply to every operation, before
    its cases. An input not of its type is one case there, or in
    `ui.md`.
  - A rule shared by several operations, not all, is a tagged
    statement of `## General`. Each operation it covers applies it in
    a case of the same tag, which reads alone:
    `1. [manager] /operations/general/manager applies.` The tests
    cite these cases; other statements cite the rule.
  - `## Initial state`: the state before the first operation.
  - Both headings are in the project's language; the script knows
    `General`, `Généralités`, `Initial state` and `État initial`.
  - An operation states its purpose only if the name and cases leave
    it unclear, then its binding (API) if any, and `Trigger: <when>`
    if nothing in `ui.md` runs it or the operation it extends, then
    `Inputs:`, each
    `name: type`, then `Cases:`, one tagged case per condition,
    errors included, then `Then:` when some statements follow the
    cases.
  - Cases in a bulleted list: exactly one applies to each state and
    each input of its type. In a numbered list: the first whose
    condition holds applies.
  - `Then:` introduces the tagged statements that hold once the cases
    are read, each saying after which cases, or `After no refusal`:
    once neither `## General` nor a case refused. With such a
    statement, the cases may leave a state and input to none.
  - A case states its condition, then the state after it and its
    result. What it does not state is unchanged. It leaves free a
    value the human does not care about, and says so: `an id no card
    has`.
  - A refused case changes nothing. It states its message only when
    `technical.md` says the project specifies messages.
  - A change of an invariant that stored data may break comes with a
    migration, an operation.
  - An operation extending another domain's operation starts with
    `Extends <path>.`
- `ui.md`: one section per element the user meets (page, component,
  command), its binding first, then:
  - what it shows, in order; one tagged case per state or outcome;
  - what the user can do: each trigger, the operation it runs, where
    each input comes from, and when it is unavailable.
  It changes only what is on display: what is open, shown or typed.
  A condition on the model, a change of it, or a computed input is an
  operation's. Every outcome of an operation it runs has a display,
  and every value shown is a field, a definition or a result.
- `contents.md`: one section per authored text: one an element of
  `ui.md` shows, or one an operation sends (an email, a notice). That
  element, or the case that sends it, cites the section. A section
  states the goal of the text, then its structure in reading order.
  Wording is free, except text in backticks, which appears as is. No
  tags: the human reads the result at the final review, as for
  `_design/`. The goal is purpose, not a reason.
- `_design/`: mockups, one per element of `ui.md` with a look of its
  own (a page, a component), named after its section, showing every
  state of it, and nothing else, values included. A component used by
  several elements has its own mockup, and theirs show it once, in
  place, in one state. `design.md` holds the look rules they cannot
  show.
- `security.md`, by the silver rule: only the threats where another
  choice would matter to the human.
  - `## Assets`: what the project protects.
  - `## Actors`: whom it defends against.
  - `## Boundaries`: where input comes from someone less trusted, and
    the actors at each, each boundary named first.
  - `## Threats`: one `###` group per boundary, under its name,
    holding the threats across it; a threat across several
    boundaries is split into one per boundary. A threat is one tagged line on an asset, then
    its ruling in nested items: `Mitigated: <how, in a few words>.`,
    then one nested item per path of a statement that mitigates it;
    `Accepted: <what the attacker still gets, and its bound>.` A
    partial ruling has both.
  - A mitigation shared by several operations is a rule of
    `## General`, applied by their cases; the threat cites the rule.
  With nothing to defend, a few lines say so. Empty, it is not
  written yet.
- A mitigation is stated where its behavior lives (e.g. a case of
  `operations.md`) and tested like any other statement.
- An operation reachable from a less-trusted actor states who may run
  it and refuses the others, in a tagged case, or by a rule of
  `## General`: `[owner] Only the owner of a board runs its
  operations.`
- A scenario: its starting state, then its steps, each a trigger of
  `ui.md` or what the user then sees, as the operations and the UI
  give it. An abuse scenario has an attacker of `security.md` as its
  actor and names the threat it plays; its steps are requests across
  a boundary, and it ends on the refusal or limit a mitigation states.

For the form of a whole specification, read the one matching the
project's UI, next to this skill: [cli.md](cli.md) for a command line,
[web.md](web.md) for a web application.

### model.md

All the data, and only the data. The state of a domain, when it
stores anything, is one type: everything the domain stores. It is the
first section, named after the domain; at the top level, `State`. A
type outside that state, e.g. the result of an operation, is data
too.

The properties of `model.md` are invariants: true of every value, in
every state. A property of one operation, e.g. which values it
returns, is in its cases.

Each section defines a type: its meaning, then its body in one of
four shapes, then its `Invariants:` list, then its `Definitions:`
list, each only when needed. A type, a field or a variant states its
meaning, unless its name makes it obvious: then its line ends after
its type.

- a product, made of fields: `` - `<field>: <type>`, <meaning>. ``;
- an entity, a product with an identity of its own: `Entity:`, then
  its fields;
- a sum, one of its variants: `One of:`, then
  `` - `<variant>`, <meaning>. `` or
  `` - `<variant>: <type>`, <meaning>. ``;
- a subset of another type, by its invariants: `` - A `<type>`. ``

```
## Email

An email address.

- A `string`.

Invariants:
- [form] One `@`, at most 254 characters, trimmed, in lower case.

Definitions:
- [normal] The **normal form** of a string: the string trimmed and in
  lower case.
- [office] An **office email**: one ending in `@example.org`.
```

- A type is one of: the path of a section of `model.md`; a base type,
  `integer`, `decimal`, `string`, `boolean`, `date`, `time`; an
  enumeration, `one of a, b, c`; or built from another type,
  `optional T`, `set of T`, `list of T`, `map from T to U`.
- A variant of a sum is a name, with a type when it carries data; a
  product variant has a section of its own. `one of a, b, c` is the
  short form of a sum whose variants carry nothing.
- A variant has no tag: a test of the values of a sum cites its
  section, e.g. `/model/language`.
- An entity's fields follow `Entity:`. It has an identity of its own:
  two entities with the same fields are still two. It is held in the
  state type of its domain; any other field typed as an entity refers
  to one held there.
- A reference names an entity of the state; with `optional`, it may
  name none. It reaches an entity of its domain, or of a domain it
  depends on. An input typed as an entity may name none: a case of
  the operation covers it.
- An invariant holds in every state and reads on one state alone. The
  invariants of a type are its validity: a value breaking one is not
  of the type.
- A condition shared by several operations is a definition of
  `model.md`, which their guards name.

## Verification

Starts at your hand-over, once the checks below pass.

1. The human reviews the changes (`git diff`), staging each file or
   hunk once read, and rules on each mark or edits the artifacts
   directly. A patch of a feature reads as a change of `docs/`
   once opened: `/dev43:open <feature> <n>`, then `git diff -- docs`
   shows the feature up to it; `/dev43:save` closes it.
2. Apply the rulings, remove the marks, and run the checks again. The
   review is done when all changes are staged, new files included.

The human also judges the size of the increment. If they decide to
split it, return to Exploration and narrow the scope, recorded in the
next commit; the rest becomes a later increment.

Script checks: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py" spec`.

- [paths] Every path a document cites resolves; `docs/` cites nothing
  in `docs_future/`.
- [names] A type or operation has the same section name in every
  document.
- [overlap] Every patch of a feature applies to `docs/` with the
  patches before it. [paths], [names], [depends], [reach], [model]
  and [definitions] also run on `docs/` after each patch, and report
  what the patch brings.
- [depends] A domain cites only itself and the domains it declares,
  never the top level, which cites any domain; dependencies have no
  cycle; each `Extends` path is an operation of a declared domain.
  The script also lists, for each changed operation, its dependent
  domains and its extensions: they are the input of [soundness].
- [reach] Every operation is run by a `ui.md`, extends an operation
  that is, or has a `Trigger:` line.
- [model] In `model.md`, a tag is in an `Invariants:` or
  `Definitions:` list; the labels of a type keep their order, each
  once; an entity is held in a field of the state, the first
  section, named after its domain, or `State` at the top level; a path used as a type is a section
  of a `model.md`, and cites like any other.
- [definitions] A name in bold names a definition of its domain or of
  a domain it depends on, a plural included.
- [outline] Every patch of a feature is an increment of its outline,
  not done; an increment without a patch names its shape,
  `code-only`, `tests-only` or `direct`, or reads `<Name> done`.
- [open] No feature is open.
- [not-testable] No statement keeps `(not testable)`: a `!` tag marks it.

Agent checks, by you, on the change:

- [placement] Every statement is in its document: data and
  invariants in the model, conditions and effects in the operations;
  `ui.md` adds only triggers and display.
- [closed] The model declares every value the operations use; every
  operation declares its inputs; exactly one case applies to each
  state and input.
- [meaning] Every type, field and variant states its meaning, unless
  its name makes it obvious.
- [duplicate] Nothing is stated twice or derivable from another line.
- [examples] Every example illustrates a statement ambiguous without
  it.
- [tags] Every statement of behavior has a tag.
- [silver] Every line closes the specification or passes the silver
  rule; delete the lines you are sure do neither.
- [why] No line gives a reason; reasons go to the commit body.

Agent check, in a fresh context (see `dev43:core`, Agent checks),
before the exit commit, gate or not, when the change touches the
model, the operations, the UI, the design, the contents, the
scenarios or the threat model:

- [soundness] The `dev43:soundness` check: the operations keep the
  invariants, the threats are ruled, and the documents agree.

## Exit

No marks remain and the human approves, or the checks pass where
Verification has no gate. Next phase: the next one of the plan.
In the last phase, the human approves at the final review (see
`dev43:core`, Final review); Next is `Pause`.

Commit as `[<increment>] Specification` (see `dev43:core`, Git).
