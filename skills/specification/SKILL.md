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
   concept.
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

- Documents, each only when needed:
  - `README.md`: the index of the documents and the domains;
  - `overview.md`: what the software is for, its non-goals. A
    capability the software lacks is a non-goal, untagged;
  - `technical.md`: stack, conventions, test and quality policy. The
    policy names the test levels and what each can observe, nothing
    more;
  - `security.md`: the threat model, always present;
  - `design.md`, `_design/`: the look;
  - `model.md`: the data, which sets the vocabulary;
  - `operations.md`: the actions on that data, queries included;
  - `ui.md`: what the user meets;
  - `contents.md`: the authored text (pages, help, emails, notices);
  - `scenarios.md`: the functional tests, the ones the human
    controls. Each scenario is one end-to-end test.
- The top level spans domains. A domain folder holds what is specific
  to it; its `README.md` declares the domains it depends on.
- A UI component shared across domains goes at the top level, or in
  the lowest domain the others depend on; each screen that uses it
  places it.
- A folder of one kind of document starts with `_`; a domain folder
  does not. `_design/` holds the mockups. Any other `_<kind>/` splits
  `<kind>.md`: each `##` section becomes a file, named by its slug and
  titled `# <domain>: <section>`; the anonymous section becomes
  `general.md`. The paths stay those of `<kind>.md`:
  `_scenarios/checkout.md` is `/scenarios/checkout`. A kind is in one
  form, never both; the human chooses it, on the agent's proposal.

### Form

Every document has one structure:

- One title, `# <domain>: <role>`. The domain is the folder's
  domain; at the top level, the software's name. The role is the file
  name: `index` for a `README.md`, `UI` for `ui.md`; the section's
  name in a folder of one kind.
- The anonymous section, between the title and the first `##`, holds
  what applies to the whole document.
- Every `##` has a free name: one subject (a concept, an operation, an
  element, a boundary, a text, a scenario). A concept or operation has
  the same name in every document.
- A section, anonymous or not, holds only clauses. A clause is its
  word on its own line, then a list:

  ```markdown
  HTTP:
  - `GET /recipes`
  ```

  A clause of one value is still a list. The words of each document
  are below, in their order, each at most once per section, in
  English whatever the project's language.
- `Statements:` is the generic clause, in any section of any
  document, at any place in it: what no other clause fits, tagged or
  not.
- A list is numbered when its order matters, bulleted otherwise. The
  lines that continue an item are indented. A nested list stays
  nested: the outcomes of an action, the ruling of a threat, an
  invariant under its field.
- Lists only, never tables. An example only where a statement is
  ambiguous without it.
- A tag is followed by a word, never by a bracket:
  `- [save] Clicking [Save] runs …`.
- An exact text the user sees is written with placeholders:
  `No task <number>.`
- No `##` is named `General`: its path is the anonymous section's.

### `README.md`

- `Depends on:`: one domain per item, its path linked to its
  `README.md`, then its role: `- [/users](users/README.md): the
  accounts.` The top level depends on every domain: the list is the
  index of the domains.
- `Documents:`: one document or folder per item, linked, then its
  role.

### `overview.md`

`Purpose:`, then `Non-goals:`.

### `technical.md`

- Anonymous section: `Stack:`, `Conventions:`, `Test levels:`,
  `Messages:` (whether the project specifies the messages of the
  refusals), and `Audit:` when the software is exposed.
- A `##` per part or deployment that needs more: `Statements:`.

### `security.md`

By the silver rule: only the threats where another choice would
matter to the human.

- Anonymous section, `Assets:`: what the project protects. With
  nothing to defend, one item, `None: <why>.` Empty, the document is
  not written yet.
- A `##` per boundary, where input comes from someone less trusted:
  - `Actors:`: whom it defends against there;
  - `Threats:`: one tagged item per threat across it, on an asset; a
    threat across several boundaries is split into one per boundary.
    Its ruling is nested: `Mitigated: <how, in a few words>.`, then
    one nested item per path of a statement that mitigates it;
    `Accepted: <what the attacker still gets, and its bound>.` A
    partial ruling has both.
- A mitigation is stated where its behavior lives (e.g. a case of
  `operations.md`) and tested like any other statement. A mitigation
  shared by several operations is a rule of `All operations:` or
  `Shared rules:`; the threat cites the rule.

### `model.md`

All the data, and only the data. A `##` per concept:

- `Meaning:`, then:
  - `Fields:`: `name: type`, its meaning. An invariant on that field
    alone may be nested under it, tagged.
  - `Invariants:`: tagged, each naming its fields; for one on several
    fields or concepts, and allowed for any.
  - `Definitions:`: a name for something derived from the fields,
    untagged, the name first: `- Favourite: a recipe whose rating has
    5 stars.`
- or, for an enumeration, `Values:` alone after `Meaning:`, untagged,
  numbered when ordered.

Rules:

- One concept is the state: everything the software, or the domain,
  stores. Its name is free. Every value an operation reads or changes
  is in the model.
- A type is the path of a concept, or `integer`, `decimal`, `string`,
  `boolean`, `date`, `time`, `one of a, b, c`, `optional T`,
  `set of T`, `list of T`, `map from T to U`.
- An invariant holds in every state and reads on one state alone.
  Invariants are only in the model. How a value is obtained or changed
  (entered, computed, imported, initialized) is an operation.
- Data read from outside is a concept of its own.

### `operations.md`

Every way the state is read or changed.

- Anonymous section:
  - `Statements:`;
  - `All operations:`: what applies to every operation, before its
    cases. An input not of its type is one case there, or in
    `ui.md`;
  - `Shared rules:`: what several operations apply, not all. Each
    operation it covers applies it in a case of the same tag, which
    reads alone: `1. [known] /recipes/operations/known applies.` The
    tests cite these cases; other statements cite the rule;
  - `Initial state:`: the state before the first operation.
- A `##` per operation:
  - `Purpose:`, only if the name and the cases leave it unclear;
  - `HTTP:`: its HTTP binding, if any;
  - `Trigger:`: when it runs, if nothing in `ui.md` runs it nor the
    operation it extends;
  - `Extends:`: the path of the operation of another domain it
    extends;
  - `Inputs:`: each `name: type`;
  - `Cases:`: one tagged case per condition, errors included. One
    with no condition has one case, `[result] Always: …`;
  - `Then:`: the tagged statements that hold once the cases are read,
    each saying after which cases, or `After no refusal`: once neither
    `All operations:` nor a case refused. With such a statement, the
    cases may leave a state and input to none.

Rules:

- Cases in a bulleted list: exactly one applies to each state and
  each input of its type. In a numbered list: the first whose
  condition holds applies.
- A case states its condition, then the state after it and its
  result. What it does not state is unchanged. It leaves free a value
  the human does not care about, and says so: `an id no card has`.
- A case changes only the state of its domain. A domain that depends
  on it adds its own effects by extending the operation.
- A refused case changes nothing. It states its message only when
  `Messages:` of `technical.md` says the project specifies them.
- A change of an invariant that stored data may break comes with a
  migration, an operation.
- An operation reachable from a less-trusted actor states who may run
  it and refuses the others, in a tagged case, or by a rule of
  `All operations:` or `Shared rules:`: `[owner] Only the owner of a
  board runs its operations.`

### `ui.md`

What the user meets.

- Anonymous section, `Statements:`: what applies to every element.
- A `##` per element (page, component, command):
  - `Route:` (web) or `Command:` (CLI): where it is reached, and on
    what condition;
  - `Mockup:`: its file in `_design/`;
  - `Reads:`: the operations whose results it shows;
  - `Shows:`: one tagged item per part, state or outcome. Numbered
    when its order is the display order, bulleted otherwise, each item
    then stating its place or condition. A CLI's output is `Shows:`
    too;
  - `Actions:`: one tagged item per trigger: the operation it runs,
    where each input comes from, and when it is unavailable; each
    outcome's display nested under it, tagged. A CLI command runs its
    operation here.
- A part with a list of its own is an element of its own, placed by
  the element that shows it.

Rules:

- It changes only what is on display: what is open, shown or typed. A
  condition on the model, a change of it, or a computed input is an
  operation's.
- Every outcome of an operation it runs has a display, and every value
  shown is a field, a definition or a result.

### `contents.md`

One `##` per authored text: one an element of `ui.md` shows, or one
an operation sends (an email, a notice).

- Anonymous section: `Statements:`; `Constraints:`, shared by all the
  texts.
- A text: `Goal:`, its purpose, not a reason; then, each when needed,
  `Structure:` (numbered, in reading order), `Constraints:` (exact
  texts, required links), `Example:` (illustrates, does not bind; a
  full text is a code block inside an item).
- A text names nothing that uses it: the element, or the case that
  sends it, cites it.
- Wording is free, except text in backticks, which appears as is. No
  tags: the human reads the result at the final review, as for
  `_design/`.

### `design.md`, `_design/`

- `_design/`: mockups, one per element of `ui.md` with a look of its
  own (a page, a component), which names it under `Mockup:`, showing
  every state of it, and nothing else, values included. A component
  used by several elements has its own mockup, and theirs show it
  once, in place, in one state.
- `design.md` holds the look rules the mockups cannot show,
  `Statements:` only: those of the look as a whole in the anonymous
  section, those of one element under a `##` of its name in `ui.md`.

### Scenarios

A `##` per scenario:

- `Threat:`, for an abuse scenario only: the path of the threat it
  plays. Its actor is an attacker of `security.md`, its steps are
  requests across a boundary, and it ends on the refusal or limit a
  mitigation states.
- `Start:`: the starting state, one fact per item, who acts included.
- `Steps:`, numbered: each a trigger of `ui.md`, or what the user then
  sees, as the operations and the UI give it.

For the form of a whole specification, read the one matching the
project's UI, next to this skill: [cli.md](cli.md) for a command line,
[web.md](web.md) for a web application.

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

- [paths] Every path a document cites resolves, and every file of a
  `Mockup:` exists; no `##` is named `General`; no path is defined
  twice; `docs/` cites nothing in `docs_future/`.
- [names] A concept or operation has the same section name in every
  document.
- [form] Every document follows the Form: its title from its path; in
  each section, only clauses of its document's words, in their order,
  each once and followed by a list; every operation has `Cases:`;
  `Values:` alone after `Meaning:`; every `##` of `design.md` names an
  element of a `ui.md`; a kind is in one form, a file of `_<kind>/`
  one section.
- [overlap] Every patch of a feature applies to `docs/` with the
  patches before it. [paths], [names], [form], [depends] and [reach]
  also run on `docs/` after each patch, and report what the patch brings.
- [depends] A domain cites only itself, the top level and the domains
  it declares, and the top-level `security.md` any domain;
  dependencies have no cycle; each `Extends` path is an operation of
  a declared domain. The script also lists, for each
  changed operation, its dependent domains and its extensions: they
  are the input of [soundness].
- [reach] Every operation is run by a `ui.md`, extends an operation
  that is, or has a `Trigger:`.
- [outline] Every patch of a feature is an increment of its outline,
  not done; an increment without a patch names its shape,
  `code-only`, `tests-only` or `direct`, or reads `<Name> done`.
- [open] No feature is open.
- [tag-start] Every tag is followed by a word, never by a bracket.
- [not-testable] No statement keeps `(not testable)`: a `!` tag marks it.

Agent checks, by you, on the change:

- [placement] Every statement is in its document: data and
  invariants in the model, conditions and effects in the operations;
  `ui.md` adds only triggers and display.
- [closed] The model declares every value the operations use; every
  operation declares its inputs; exactly one case applies to each
  state and input.
- [meaning] Every concept and field states its meaning, unless its name
  makes it obvious.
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
