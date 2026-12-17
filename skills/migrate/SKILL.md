---
name: migrate
description: Dev43 migration of a project to the current form, from Dev43 3 or from an earlier minor version of Dev43 4. Loaded by dev43:core when the major or minor version of the project's Dev43 trailer is lower than the plugin's. Rewrites the specification and the tests' citations, without changing any decision.
---

# Migration

Load `dev43:core` first if it is not loaded.

Goal: the specification in the current form, every decision kept, and
the tests citing it. A migration changes the form, never a decision,
except the deletions the human approves. A statement the current form
requires and the old one left open states the current behavior of the
code, marked `@dev43:unsure` for the human. A line that only gives the
form (inputs, types, the state concept) needs no mark.

## Start

- The migration starts in Pause. If an increment is in progress,
  finish it under the old rules first, then migrate.
- Propose it as one increment, `migrate`, whatever the size, with
  phases Specification and Tests, then Implementation only if a new
  test fails. Its gates: Specification Verification, where the human
  reviews the whole changed specification; Specification Exploration
  too when the migration closes the specification (to 4.3), which
  raises decisions.
- From Dev43 3: the rewrite of [From Dev43 3](#from-dev43-3), in the
  current form. From Dev43 4: the [minor steps](#minor-steps) after the
  project's version, in order, in the same increment.
- On `next`, the commits of the increment record `Dev43:` the new
  plugin version.

## From Dev43 3

Rewrite `spec/main/` into `docs/`, in the form of the
`dev43:specification` skill:

- `data-model.md` becomes `model.md`; `technical.md` stays; each
  feature-area page splits into the operations, UI and scenarios it
  holds, at top level or in a domain folder. Agree on the domains with
  the human when the split is not obvious.
- Every statement of behavior gets a tag. Rule IDs disappear: list,
  in the commit body, each rule ID with the path that replaces it.
- Run the agent checks of the specification. Apply the deletions of
  [duplicate] and [why]; propose those of [silver] and [examples] to
  the human, as marks.
- Move `spec/BACKLOG.md` to `docs_future/BACKLOG.md`, and delete
  `spec/`. Files the process does not own stay as they are.
- List the rules of the project's `CLAUDE.md` that name a removed
  phase or step (Integration, a change page, a human review of tests
  or code); the human rewords them at the review.
- An agent checks, in a fresh context, that every v3 statement maps to
  a v4 line, and that v4 adds only marked lines and lines of form.
  The mapping goes in the commit body.

The human reviews the whole of `docs/` at the Verification gate. The
hand-over lists the deletions, the marks and the `CLAUDE.md` rules to
reword; the mappings stay in the commit body.

## Minor steps

Each step brings `docs/` and `docs_future/` to the form of the
`dev43:specification` skill on one point. A rule the step does not
name is unchanged. A step writes the form of its version; a later
step rewrites it. Changes of the process alone (gates, the scope of
an increment, the checks) need no step. When no step applies, tell
the human what changed and record the new version in your next
commit, without an increment.

### To 4.3: the specification is closed

1. Run `dev43:soundness` on the whole of `docs/`, in a fresh context:
   its findings are the open points.
2. `model.md` declares all the data: the state concept, a type on
   every field, the invariants. How a value is obtained or changed
   moves to an operation.
3. Every operation has `Inputs:` and `Cases:`, one case per state and
   input, errors included; `## Initial state` exists; an operation no
   `ui.md` runs has a `Trigger:` line.
4. `ui.md` gives every operation a trigger and every outcome a
   display. A condition on the model or a computed input moves to the
   operation.
5. A refused case states its message only if `technical.md` says the
   project specifies messages. If it does not, ask the human in
   Exploration whether to add that line or to drop the messages.
6. When `## General` sections of several domains refuse (a malformed
   body, no session, an unknown id), state which refusal comes first
   where they meet. Probe the code with a request for each pair of
   refusals; its order stands, marked.

The open cases are the decisions of Exploration: the human settles
them, or the code's behavior stands, marked.

### To 4.4: contents and mockups

- The authored text (pages, help, emails, notices) moves from `ui.md`
  and `design/` to `contents.md`, untagged. A test that cited a moved
  tag cites the `ui.md` element instead; one that checked only the
  wording is proposed for deletion.
- `design/` has one mockup per element of `ui.md` with a look of its
  own, components included; a page's mockup shows a component once, in
  place.
- Tags not in the project's language: propose the renaming to the
  human; on approval, the citations follow.

### To 4.5: ordered cases and Then:

Rewrite where it shortens an operation: statements repeated in several
cases become `Then:` statements, saying after which cases; cases whose
conditions read in order ("otherwise", "if none refused") become a
numbered list; statements on every operation go to `## General`.
Bulleted cases keep their meaning as they are.

### To 4.6: the texts an operation sends

A text an operation sends (an email, a notice) gets its own section
of `contents.md`, cited by the case that sends it; the `ui.md`
element that cited it for that operation drops the citation.

### To 4.7: the test levels

The test policy of `technical.md` names the test levels of the
project and what each can observe. The existing tests stay: propose a
backlog entry to remove those that repeat a lower level.

### To 4.8: the threat model, the folders of one kind of document

- Every `design/` becomes `_design/`, in the domain folders and in
  `docs_future/<feature>/` too; what refers to the old path follows
  (the index of `README.md`, sometimes a build file).
- `docs/security.md` is created with its title alone, and
  `docs_future/BACKLOG.md` gets the entry `- Write the threat model.`,
  a `specify-existing` increment.

When this is the only step, the increment is a Specification phase
alone, its Verification the one gate.

### To 4.9: rules of General applied by cases, the form of the threats

- A case repeated in several operations, same tag and same statement,
  becomes a rule of `## General` with that tag; each case keeps its
  tag and applies the rule. Citations of the cases stay; a statement
  listing them cites the rule. The same statement under different
  tags: propose one tag to the human, as in 4.4; on approval, the
  citations follow.
- In `security.md`, each boundary is named first; the threats go under
  one `###` per boundary, their ruling in nested `Mitigated:` and
  `Accepted:` items. A threat across no listed boundary is an open
  point: propose the boundary to the human. A threat across several
  boundaries is split into one per boundary, each with its own tag;
  the other tags stay.

### To 4.10: the threats read without their paths

In `security.md`:

- `Mitigated:` says how in a few words, its paths below it, one
  nested item each.
- `Accepted:` states what the attacker still gets, and its bound, as
  the code gives it; mark it `@dev43:unsure` when the code leaves it
  unclear.
- A mitigation listing the cases of several operations that state the
  same thing: those cases become a rule of `## General`, as in 4.9,
  and the threat cites the rule.

### To 4.11: a word after each tag

- A tag directly followed by a bracket, as the script lists them in
  [tag-start], gets a word between them, the one the project uses
  elsewhere for that element: `- [save] [Save] runs …` becomes
  `- [save] Clicking [Save] runs …`. Tags and paths stay.

### To 4.12: tags that no test cites

- A statement ending with `(not testable)`, as the script lists them
  in [not-testable], loses it, and its tag starts with `!`:
  `[x] … (not testable)` becomes `[!x] …`. Paths stay.

### To 4.13: one patch per increment of a feature

Each feature of `docs_future/` in the `×`/`…` form becomes its
patches (see `dev43:specification`, [future.md](../specification/future.md)):

1. `check.py render-legacy <feature> <dir>` writes it applied.
2. For each increment of the outline that lists sections, in order:
   `check.py open <feature> <n>`, write into `docs/` its sections as
   `<dir>` reads them, a `(part)` section in the version the
   increment needs, so that `docs/` is closed; then `check.py save`.
   A mockup the increment lists goes in its patch.
3. Delete the other files of the feature, and rewrite each outline
   entry as `<n>. <Name>: <its goal>`, without its paths.
4. `check.py render <feature>` matches `<dir>`: `diff -r` of the two
   differs only in blank lines.

No test changes. When this is the only step, the increment is a
Specification phase alone, its Verification the one gate.

### To 4.15: a case changes only the state of its domain

- An effect of a case on the state of another domain moves to an
  operation of that domain, new or existing, with the same
  condition; the operation of the dependent domain becomes
  `Extends <path>.` of it, keeping its own effects.
- A domain left with data but no operation of its own may instead
  merge with the domain that changed it. Each move or merge is a
  decision for the human.
- Tests citing a moved case cite its new path.

### To 4.16: normalised documents

Every document of `docs/` and of the patches of `docs_future/` takes
the Form of `dev43:specification`. The form changes, never a
statement; a choice the text does not settle is marked.

- Titles: `# <domain>: <role>`.
- Prose becomes clauses: a v4 label becomes its clause word, a
  one-line binding (`At`, `Command:`, `HTTP:`, `Trigger:`,
  `Extends`) a one-item list, other prose `Statements:`. Labels in
  another language are translated.
- `README.md`: the index becomes `Documents:`, and `Depends on:` one
  linked item per domain; the top level lists every domain.
- `overview.md`: the text becomes `Purpose:`, `## Non-goals` the
  clause.
- `technical.md`: what the rules read goes to `Stack:`,
  `Conventions:`, `Test levels:`, `Messages:`, `Audit:`; the rest to
  `##` subjects, under `Statements:`.
- `security.md`: `## Assets` becomes `Assets:`; each boundary a `##`
  holding its `Actors:` and its `Threats:`, as `## Actors`,
  `## Boundaries` and `## Threats` gave them.
- `model.md`: the meaning, fields and definitions go to `Meaning:`,
  `Fields:`, `Definitions:`; an invariant on one field stays nested
  under it, others go to `Invariants:`. An enumeration becomes
  `Values:`, untagged; the citations of its tag go.
- `operations.md`: `## General` goes to the anonymous section: what
  every operation meets before its cases to `All operations:`, the
  rules applied by cases to `Shared rules:`, the rest to
  `Statements:`; `## Initial state` becomes `Initial state:`. An
  operation without `Cases:` gets one, `[result] Always: …`, keeping
  the tag of its statement.
- `ui.md`: `## General` goes to `Statements:`; `At` becomes `Route:`;
  a CLI's `runs` moves to `Actions:` and `Prints:` becomes `Shows:`;
  `Shows, top to bottom:` becomes a numbered `Shows:`, `Shows, by
  state:` a bulleted one; an element with a mockup names it under
  `Mockup:`. A labelled part with a list of its own becomes an element
  of its own, placed by its element.
- `contents.md`: the goal, the structure and the constraints go to
  their clauses; `Sent by …` goes.
- `design.md`: a rule of one element moves under a `##` of its name.
- Scenarios: `Plays <path>.` becomes `Threat:`, the starting state
  `Start:`, the steps a numbered `Steps:`.
- Paths: rewrite the citations of what moved, in the documents and in
  the tests: `/operations/general/<tag>` becomes `/operations/<tag>`,
  `/operations/initial-state/<tag>` `/operations/<tag>`,
  `/ui/general/<tag>` `/ui/<tag>`, `/security/threats/<tag>`
  `/security/<boundary>/<tag>`, and the paths of a part made an
  element. A tag of an anonymous section sharing a slug with a `##`
  is renamed, marked. A test left with no citation is proposed for
  deletion.

The patches of a feature, before `docs/` changes:

1. For each patch, `check.py render <feature> <dir n> --to <n>`
   writes its version.
2. Once `docs/` is converted, convert each version, delete the
   patches, and for each increment in order: `check.py open <feature>
   <n>`, write its converted version into `docs/`, `check.py save`.
3. `check.py render <feature>` matches the last converted version.

`check.py spec` lists in [form] what is left. No behavior changes:
when this is the only step, the increment is Specification and Tests,
the Tests changing citations only, its Verification the one gate.

### To 4.17: the anonymous section and the folders in the paths

In the documents, the patches of `docs_future/` and the citations of
the tests:

- A tag of an anonymous section takes the segment `general`:
  `/<file>/<tag>` becomes `/<file>/general/<tag>`.
- A `##` named `General` is renamed, marked, and its citations follow.
- A file of a `_<kind>/` folder holding several `##` goes back into
  `<kind>.md`, or splits into one file per section: propose one to the
  human. Its paths drop the file: `/scenarios/<file>/<scenario>`
  becomes `/scenarios/<scenario>`. A section named like one of
  another file is renamed, marked.

`check.py spec` lists in [paths] what is left. No behavior changes:
the increment is Specification and Tests, as in To 4.16.

## Tests

- Existing tests change only their citations: each name, rule ID or
  moved path becomes the paths of what the test checks.
- Each tag without a test gets one, written as in the Tests skill. It
  checks the current behavior: one that fails is a counterexample, to
  raise to the human.
- Run the script check [coverage].
- An agent checks, in a fresh context, that each new citation matches
  what its test checks. The checks [faithful] and [cases] apply only
  to the new tests; a gap it finds in the coverage of existing tests
  is proposed as an entry in `docs_future/BACKLOG.md`.

## Implementation

Only if a new test fails and the human decides the code is wrong: fix
the code, as in the Implementation skill.

## Exit

The final review, as in `dev43:core`. Then Pause, under the current
rules.
