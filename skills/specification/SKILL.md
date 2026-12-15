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
  - `README.md`: the index of the documents;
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
  - the scenarios, in `scenarios.md` or in `_scenarios/`, never both:
    the functional tests, the ones the human controls. Each scenario
    is one end-to-end test.
- The top level spans domains. A domain folder holds what is specific
  to it; its `README.md` declares the domains it depends on:
  `Depends on: /tasks, /users.`
- A UI component shared across domains goes at the top level, or in
  the lowest domain the others depend on; each screen that uses it
  places it.
- A folder of one kind of document starts with `_`; a domain folder
  does not. `_scenarios/` holds several files, grouped as the project
  likes, one `##` section per scenario; its paths drop the `_`:
  `/scenarios/checkout/<scenario>`.
- One `##` section per concept or operation, with the same name
  across documents.
- `model.md`: all the data, and only the data.
  - A concept states its meaning, then its fields (`name: type`, its
    meaning), then its invariants, each tagged.
  - One concept is the state: everything the software stores. Every
    value an operation reads or changes is in the model.
  - A type is the path of a concept, or `integer`, `decimal`,
    `string`, `boolean`, `date`, `time`, `one of a, b, c`,
    `optional T`, `set of T`, `list of T`, `map from T to U`.
  - An invariant holds in every state and reads on one state alone.
    Invariants are only in the model. How a value is obtained or
    changed (entered, computed, imported, initialized) is an
    operation.
  - A name for something derived from the fields is a definition,
    untagged.
  - Data read from outside is a concept of its own.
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
  - A case changes only the state of its domain. A domain that
    depends on it adds its own effects by extending the operation.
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
- An exact text the user sees is written with placeholders:
  `No task <number>.`
- A tag is followed by a word, never by a bracket:
  `- [save] Clicking [Save] runs …`.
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
  - `## Threats`: one `###` per boundary, under its name, holding the
    threats across it; a threat across several boundaries is split
    into one per boundary. A threat is one tagged line on an asset, then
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
- Use nested lists, never tables. An example only where a statement is
  ambiguous without it.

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

- [paths] Every path a document cites resolves; `docs/` cites nothing
  in `docs_future/`.
- [names] A concept or operation has the same section name in every
  document.
- [overlap] Every patch of a feature applies to `docs/` with the
  patches before it. [paths], [names], [depends] and [reach] also
  run on `docs/` after each patch, and report what the patch brings.
- [depends] A domain cites only itself, the top level and the domains
  it declares, and the top-level `security.md` any domain;
  dependencies have no cycle; each `Extends` path is an operation of
  a declared domain. The script also lists, for each
  changed operation, its dependent domains and its extensions: they
  are the input of [soundness].
- [reach] Every operation is run by a `ui.md`, extends an operation
  that is, or has a `Trigger:` line.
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
