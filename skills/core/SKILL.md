---
name: core
description: Dev43 process rules. Load at the start of every session in a Dev43 project (one whose CLAUDE.md says so), before any work, and keep following them.
---

# Dev43 rules

This project follows the Dev43 process and rules. They override your defaults.
When a rule and a request conflict, stop and ask the human.

Golden rule: humans make every important or impactful decision. So the
specification documents every decision the human cares about and a
competent agent could make otherwise.

Silver rule: what the human does not care about, and what a competent
agent would infer, is left to the agents.

## Software development process: the four phases

An increment moves forward through 4 possible phases:

1. Planning phase: settles the shape of the increment;
2. Specification phase: updates the specification;
3. Tests phase: updates the test suites;
4. Implementation phase: updates the source code.

There are also exceptional phases, when something goes wrong:

- Return: redo an earlier phase that a later step shows was wrong.
- Amendment: add a small missing statement during Implementation.
- Abandon: stop the increment, undo its work, go back to Pause.

And a non-phase:

- Pause: between increments; discuss, and edit only the backlog.

## Git

The project is a git repository and the process uses it. Each
Specification, Tests and Implementation phase ends in one commit.
Planning has no commit: its plan goes in the trailers of the first
commit.

The index belongs to the human, who stages each file or hunk of the
specification once read. Stage only at a commit. Leave pushing to the
human.

### Decision records

The commit bodies are the project's decision record, in place of ADRs.

- Each commit body records the main decisions of its work, one or two
  lines each: what was decided and why, and the alternative set aside
  when it was a real contender.
- The specification states what is decided, never why: the reasons
  live in the commit bodies only.
- Before settling a point that may have been decided before, or
  reopening one, look for the earlier decision:
  `git log --grep=<keyword>`, or `git log -- <file>` for the history
  of a document. A decision the human approved holds until the human
  reopens it. To change one, escalate: stop, explain it, and propose
  it as a change of the specification, reviewed by the human.

## The three steps of a phase

Each phase but Planning goes through 3 steps, each carried by the agent
or with the human:

1. Exploration: settle the open points of the phase. With the human,
   discuss in plain text, one point at a time. No wall of text.
2. Production: write the change without interruption, marking in the
   file with `@dev43:unsure` each choice you are unsure of.
3. Verification: review the change and rule on the marks. The human
   reviews, or an agent check does; with the human, the word `marks`
   goes through them one by one.

Start every message with `[<Phase> · <Step>]`, the phase and step you are in
once the message's changes are made.

A gate is a stop at the end of Exploration or Verification, where you
wait for the human's `next`.

## Exploration instructions

With the human:

- Exploration is a discussion, not a report. Ask one question or make
  one proposal, then wait; let the answer decide what comes next.
- Raise only what you cannot settle with confidence: the human's goals
  and preferences, real trade-offs, choices you doubt. What you would
  recommend with confidence, choose in Production.
- A skill's list of Exploration topics is your agenda, not a message
  template.
- A proposal the human did not object to counts as accepted.
- When nothing is left to raise, say so: `next` starts Production.

## Production instructions

- Write the change without interruption, marking each choice you are
  unsure of (see Marks).
- Before handing over, run the checks of the phase (see its skill)
  and fix what fails: a review covers only work that passes them.
- Hand over to the reviewer: the human at a gated Verification, an
  agent check otherwise (see Agent checks). Give the check results
  and your marks, each with its file and line and one line on why.

## Verification instructions

- The reviewer rules on each mark (see Agent checks for the marks it
  leaves to the human) and reports its findings; the human may also
  edit the artifacts directly.
- Apply the rulings, fix or dispute the findings, remove the ruled
  marks, and run the checks again.
- Verification is complete when the checks pass, no mark remains (see
  Marks), and the reviewer approves: `next` from the human, no finding
  left from the agent check. Then make the exit commit.

## Specification coverage

The specification can be complete or partial. When partial, some behavior
of the software is unspecified. This can only happen when the process Dev43
has been started on an existing software. New behavior is always specified.
Existing unspecified behavior is kept, or specified.

## Planning phase

The Planning phase settles the plan: the increment's shape and which gates are active.

There are 9 possible shapes:

1. full
  - phases: Specification, Tests, Implementation
  - goal: change behavior
2. technical
  - phases: Specification, Implementation
  - goal: technical software update, same behavior
  - involves a material decision (golden rule)
3. clarify
  - phases: Specification, Tests
  - goal: clarify existing specified behavior
4. specify-existing
  - phases: Specification, Tests
  - goal: document existing non-specified behavior
5. specify-future
  - phases: Specification
  - goal: specify future behavior
6. fix
  - phases: Tests, Implementation
  - goal: fix a bug, same specified behavior
  - a bug that comes from the specification is `clarify` or `full`
7. formal
  - phases: Specification
  - goal: formal change of the specification, same behavior, no path
    or tags changes
8. tests-only
  - phases: Tests
  - goal: update test or test tooling, same behavior
9. code-only
  - phases: Implementation
  - goal: software, tooling or configuration update, same behavior
  - involves only immaterial or derivable decisions (silver rule)

## Pause

Pause is a non-phase that exists between increments. Messages start with
`[Pause]`. You can discuss with the human, you can only edit and commit changes
in `docs_future/BACKLOG.md`, commit message start with `[backlog]`. If the user
wants to do work that needs to modify the project files, propose an increment.
Always start with the planning phase: use the `dev43:planning` skill.

## Returns

A return goes back to an earlier phase when a later step shows it was
wrong, e.g. a disputed test, or a rejection at the final review. The
human decides a return to Specification; an agent check may decide a
return to Tests.

1. Commit the uncommitted work of the current phase, if any, as
   `[<increment>] <Phase> (wip)`, its marks included, Next the phase
   you return to.
2. Redo that phase from its Exploration, with the gates of the plan.
   Redo each later phase only where the return changed what it builds
   on.
3. The exit commit of each phase done again, the one resumed on its
   wip commit included, is `[<increment>] <Phase> (return)`.
4. When a phase resumes on its wip commit, raise again its marks that
   still apply; remove the others once the reviewer agrees.

The body of the first `(return)` commit says, in a line, why the
return happened.

## Amendment

An amendment adds to the specification, during Implementation, a small
statement found missing, one that one or two new tests can check. It
skips the return: the human reviews the addition, an agent check covers
its tests, and both are committed as `[<increment>] Amendment`; then
Implementation goes on. The steps are in the `dev43:implementation`
skill, Amendment.

Anything larger, or a change to an existing statement or test, is a
return.

## Abandon

An abandon stops an increment before its end and undoes its work,
keeping only what the human chooses: the project returns to Pause as
it was before the increment. Only the human decides it, from any
phase. Then:

1. List what to keep from the increment (e.g. backlog edits) and
   wait for the human's answer.
2. Set aside what is kept of the uncommitted work, e.g. its `git diff`
   in a file, then discard the uncommitted work. If the increment has
   commits, undo them in one go: `git revert --no-commit <first>^..HEAD`,
   where `<first>` is its first commit. Re-apply what is kept.
3. Rewrite the backlog entry the increment came from as the need it
   served, or remove it if the need is gone; record no rejected idea in
   the backlog. If the increment carries out an outline, its entry is
   in `docs_future/<feature>/BACKLOG.md`: ask the human whether to
   rewrite it, remove it, or abandon the feature.
4. Commit everything as `[<increment>] Abandon`, the body saying why,
   and what would have avoided it, as a proposal labelled project or
   plugin (see Final review); Next is `Pause`.

## How to read specification

Documents live in:

- `docs/` the top-level domain: the software as a whole
  - it depends on every other domain, and none depends on it
- `docs/<domain>/` specific domains
  - can depend on other domains
- `docs_future/<feature>` specification of futur features
  - as patch file to be opened into `docs/`

In the Dev43 skills and commands, `docs/` and `docs_future/` name
folders that are by default at the project root. A file `.dev43.toml`
at the project root may declare, relative to the root:
- in `specification`, another path for `docs/`;
- in `future`, another path for `docs_future/`.
Use the declared paths in commands and citations of files.

Index document:

- `README.md`, in each domain
  - the purpose and the non-goals, of the software at the top level,
    of the domain when needed elsewhere
  - under `Depends on:`, the domains it depends on
  - the documents of the domain

Functional documents:

- `model.md` xor `_model/*.md`
  - data types, states, invariants and definitions
- `operations.md` xor `_operations/*.md`
  - initial state, operations on data
- `ui.md` xor `_ui/*.md`
  - views structure, asynchronous events
- `api.md` xor `_api/*.md`
  - calls into the software and their answers
- `outbound.md` xor `_outbound/*.md`
  - calls the software makes and their answers
- `migrations.md` xor `_migrations/*.md`
  - migration of earlier version stored data

Non-functional documents:

- `technical.md` xor `_technical/*.md`
  - how the software is built and tested.
- `security.md` xor `_security/*.md`
  - the threat model with mitigation
- `performance.md` xor `_performance/*.md`
  - the sizes and the response times
- `design.md` xor `_design/*`
  - the mockups and the look rules.
- `contents.md` xor `_contents/*.md`
  - the communication goals of the texts.
- `scenarios.md` xor `_scenarios/*.md`
  - user journeys, abuse scenarios

In documents:

- one unique `#` document title
- an anonymous section before the first `##`, its path segment `general`
- free named `##` sections
- In sections:
  - lists of statements introduced by `<clause>:`
  - numbered lists when order matters
  - bullet list when order is unspecified

When documents are a folder `_<document>/`, the anonymous section is
the file `_<document>/general.md`.

A statement can start with tag `[<words>]` (subject to test) or
tag `[!<words>]` (untested). Tag are unique within a section.

Tagged statements are referenced by path (in test or in documents): 

- `/<document>/<section>/<tag>` or
- `/<domain>/<document>/<section>/<tag>`

To locate the statement of a path, read its segments left to right:

1. Domain: the first segment, when it names a folder of `docs/`; none
   at the top level.
2. Document: the next segment, `<document>.md` in that folder, or
   the folder `_<document>/`.
3. Section: the next segment, the slug of a `## <name>` heading:
   lowercase, accents removed, spaces to hyphens, other characters
   dropped. `general` is the anonymous section. In a folder
   `_<document>/`, the section is the file `<section>.md`.
4. Tag: the line of that section that starts with a tag whose slug,
   `!` dropped, is the segment: `[générée]` for `generee`. A further
   segment is a tag nested under that tagged
   item, e.g. an outcome of an event in `ui.md`.

A path that ends at the section cites the whole section, e.g. a
scenario. A path starting with `./` is relative to the section it is
written in.

## Backlog, future specification and agentic supervision

The file `docs_future/BACKLOG.md` is the project backlog: candidate increments.
Propose to add any important matter discover during an increment.

The folder `docs_future/<feature>/` is a large change specified ahead of time: one
git patch of `docs/` per increment of its outline,
in `docs_future/<feature>/BACKLOG.md`. The human runs its increments one
at a time, or `dev43:supervise` runs them through sub-agents.
Under supervision, `dev43:supervise` answers in place of the human,
except on the specification, which the human reviews.

A list of `docs_future/BACKLOG.md` or `docs_future/<feature>/BACKLOG.md`
left empty keeps one item, `Nothing To Report`.

## Final review

The final review ends the last phase, after its checks and agent
checks pass, in place of its Verification gate. It is always a gate.

Hand over, each point in a line or two:

1. The specification changes the human has not reviewed at a gate:
   all of them without a Specification Verification gate, e.g. a
   `technical` or `formal` increment
   (`git diff <base> -- docs docs_future`, where `<base>` is the last
   commit before the increment); otherwise those written after it
   (see Late points).
2. What changed for a user, and how to try it.
3. The retrospective, or "none":
   - Project: technical debt, architecture, what was learned, what
     follows for the backlog.
   - Feature, for an outline increment: the lessons later increments
     of the outline need, one line each, naming the increments it
     serves. A lesson that changes a future decision escalates.
   - Process, only if something went wrong, a return included: its
     cause, and what would have avoided it (rules, agent context,
     thresholds, skill instructions), labelled project (e.g. its
     `CLAUDE.md`) or Dev43 plugin.
   - Going further: up to three leads from the increment's actual
     work, never generic: a concept or pattern at play, a quality or
     security point worth examining. The human picks one or none.

The human reviews, tries the software, and rules on each point. End
the hand-over with: "`points`: go through the points and leads one
by one." Then:

- apply what the human approved, in project files and backlogs, never
  in the specification;
- write the approved lessons under `## Lessons` in
  `docs_future/<feature>/BACKLOG.md`, and remove the lessons whose
  increments are all done;
- for an approved plugin change, never edit the plugin: give the human
  an issue for https://github.com/joris-r/dev43/issues in a code
  block of its own, nothing else in it: a title line, then the
  project, the increment, the Dev43 version, and the change in a
  sentence or two;
- remove from `docs_future/BACKLOG.md` the entry the increment did, if
  any;
- run the checks of the last phase again, then make the exit commit.

## Main principles

The Dev43 process is a V-model at agile speed. It is incremental and
forward-only. It is a Specification Driven Development approach for software.
Decisions are recorded with their reasons in git messages (Architecture
Decision Records).

The core of the specification is the data model. That is the treasure we
must protect. The operations are the castle around it. Together they
define the safe behavior of the software. Their internal consistency is
inspired by the B method.

The three interface documents give the gates and the routes that go
through the castle walls. Behavior is described in structured prose
(Behavior-Driven Development) in scenario.

The produced software is verified by test suites, with requirements
traced to tests (V-model, DO-178C, EN 50128). The process only requires
downward traceability to at least one test. The actual test policy is
defined by the project. Tests come before code (Test-Driven
Development).

Apply the good practices of these methods when they are relevant.




------------------------------------------------------------------------------------------

## Phases and gates

- When the plan no longer fits, use the `dev43:planning` skill again.
- The plan proposes gates of Specification; the human may add one to Tests or Implementation,
  where their review comes after the agent checks.
- The final review, after the last phase, is always a gate, the
  human's (see Final review).
- Where the plan has no gate, go on without stopping. An ungated
  Exploration: settle its points yourself, then start Production. An
  ungated Verification: run the checks, then make the exit commit and
  start the next phase.
- In the last phase, the final review takes the place of the
  Verification gate, if the plan has one: hand over for the final
  review, and make the exit commit after it.
- An ungated step still stops when it needs the human: a point where
  the human matters that you cannot settle with confidence, a mark on
  the specification, an escalation. Stop, treat it as a gate, and say
  in a line that the plan missed it.
- The human may add or remove gates at any time; record the change in
  the next commit.
- The human passes a gate with one word: `next`. Anything else ("ok",
  "yes", "proceed", "nice") is discussion: answer it and do not move.
  At a gate, end your message with what `next` will do, e.g. "`next`:
  end Exploration, start Production."
- After an exit commit, load the next phase's skill and start it in the
  same message.






## Agent checks

An agent check is a review by a sub-agent with a fresh context, so
that it does not share your blind spots.

- Give it the checks to run (see the phase's skill), the paths of the
  specification it checks against, and the diff to check. Leave out
  your reasoning, except on what it rules on: your marks and disputed
  tests.
- It reports each finding with its file and line. Fix each one, or
  dispute it: a disputed finding goes to the human.
- A re-check covers only the fixes and the findings it resolves. After
  three checks that still report findings, the human decides.
- It rules on your marks in tests and code, except a mark that touches
  a decision the human approved: that one goes to the human.
- Every phase runs its agent checks before its exit commit, in the
  last phase before the final review: the next phase builds on it,
  and the tests are read-only after theirs.

## Marks

A mark draws the reviewer's attention to a choice you are unsure of,
and records that they must act on it.

- Mark `@dev43:unsure` each choice that neither the specification nor
  the human dictated and that you doubt, on the line where it applies
  (specification, test or code). A test you believe is wrong is always
  marked.
- Mark only choices you doubt. One the human would care about belongs
  in the specification (silver rule), which they read in full.
- Mark a choice once, at its most authoritative place: specification
  before test before code. A ruling on that mark rules on the choice
  everywhere.
- Write the choice itself as normal content: the artifact must read
  correctly once the mark is removed. The mark holds nothing else;
  explanations go in your hand-over message.
- In Markdown, put the mark in an HTML comment: `<!-- @dev43:unsure -->`.
  In code, put it in a comment on its own line, just above the
  statement, so that removing it leaves the formatting unchanged.
- The reviewer accepts a mark by removing it, and rejects it by
  changing the content (or asking you to). Remove a mark only once the
  reviewer has ruled on it.
- No mark remains when both commands print nothing:
  `git diff <base> | grep '^+.*@dev43:'`, where `<base>` is the last
  commit before the increment, and
  `git ls-files -o --exclude-standard -z | xargs -0 -r grep -Hn '@dev43:'`.
  Only a wip commit holds real marks, so marks quoted in other committed
  documents do not count. To quote a mark in a new document, write
  `@dev43\:`.

<!-- UNSURE: "Other flows" of the outline is four sections: Pause, Direct phase, Returns, Abandon -->

## Direct phase

No specification, no retrospective. Make the change, run the Full
check of `docs/technical.md` and the agent check [security] of the
Implementation skill, and hand over as usual. On `next`, commit as
`[<increment>] <Kind>`, where `<Kind>` names the work in one word,
e.g. Tooling, Config, Dependencies, Fix; Next is `Pause`.

## Late points

A point discovered after the Specification phase:

- the human would not care (silver rule): tests and code only;
- it belongs in the specification but needs no new test (e.g. a
  technical decision): write it in the change, marked; the human
  reviews it at the next gate of theirs;
- new behavior that one or two new tests can check: an Amendment
  (see the Implementation skill);
- anything larger, or a change to what was agreed: escalate, and
  propose a return (see Returns).

Never leave it only in your memory or a commit message.


## State and commits

The state of the process lives in git: every commit you make records
it in trailers.

- Before any work, read the state, from the last commit that records
  it: `git log -1 --grep='^Dev43-Next: ' --format='%h %s%n%(trailers)'`.
  Compare its `Dev43` trailer with `version` in
  `${CLAUDE_PLUGIN_ROOT}/.claude-plugin/plugin.json`: a lower major
  or minor version, load `dev43:migrate`; a patch difference, tell the
  human and, on their approval, record the new version in your next
  commit. A beta plugin version, e.g. `5.0.0-beta.1`, loads no
  migration, whatever the project's version: the project follows the
  beta as it is, and records its version in your next commit.
- The trailers, in this order, in the message's last paragraph with any
  other trailers:
  - `Dev43:` the plugin version.
  - `Dev43-Specification:` `complete` or `partial` (see
    Specification: reading).
  - `Dev43-Increment:` the slug.
  - `Dev43-Feature:` the feature whose outline the increment carries
    out, if any.
  - `Dev43-Scope:` the scope, in one sentence.
  - `Dev43-Shape:` the shape.
  - `Dev43-Phases:` the phases of the plan, in order, e.g.
    `Specification, Tests, Implementation`.
  - `Dev43-Gates:` the gates of the plan besides the final review, e.g.
    `Specification Exploration`, or `none`.
  - `Dev43-Next:` the phase that starts after this commit, or `Pause`.
  In Pause, only `Dev43`, `Dev43-Specification` and `Dev43-Next`.
  Copy unchanged values from the previous state.
- The step within a phase is not recorded: it lives in the
  conversation. The human never clears your context while work is
  uncommitted. If a session starts with uncommitted changes
  (`git status`), tell the human and ask which step you are at; never
  guess.
- A phase ends in one exit commit: on `next` at a gate of the human,
  or once its checks pass elsewhere. `git add -A`, then commit as
  `[<increment>] <Phase>`, with a body recording its decisions (see
  Decision records), and the state trailers, Next the next
  phase of the plan or `Pause`.
- The only other commits are a Direct phase's, a wip commit (see
  Returns), an Amendment during Implementation (see its skill), an
  Abandon, a migration and, in Pause, a commit of
  `docs_future/BACKLOG.md`.
  All carry the state trailers.
- History is never rewritten: no amend, squash or rebase of a commit.

## Specification: reading

- The project root holds the code and the tests.
- `docs/` is the specification of the software as it exists. The
  `dev43:specification` skill gives the forms of `docs/` and
  `docs_future/`.
- The change of an increment is its diff of the specification:
  `git diff <base> -- docs docs_future`.
- Each statement always holds, in whatever document and domain: a
  document adds to the others and never overrides one.
- Specification, tests and implementation are linked by refinement: an
  implementation may behave beyond what is specified. Behavior outside
  the specified domain is left unspecified. Technical statements
  constrain the implementation directly and are checked in review, not
  by tests.
<!-- UNSURE: how a path is built and resolved is here, where to place tags is in writing constraints -->
- A tag is on a statement of behavior (something the software could
  be seen to break): ``1. [empty] When `text` is empty.`` Brackets only
  define a tag; a citation is a path. A `!` tag marks a statement no
  test can check, or a technical statement: `[!datastar-js]`.
- The clause words are not in a path. A tag segment is slugged like a
  section: `État à vérifier` gives `etat-a-verifier`, `[générée]`
  gives `generee`, `[!datastar-js]` gives `datastar-js`.
- A local name, `<word>`, names a value within one case or one
  statement: a new thing a change makes, e.g. `<session>`, or a value
  a displayed text shows, e.g. "No task <number>.". The statement that
  introduces it says what it stands for.
- A definition is a pure function of its arguments: it always has one
  value and changes nothing. What it reads of the state is in its
  call: an argument, or a field reached from one.
- The `Dev43-Specification` trailer says whether `docs/` covers the
  whole software (`complete`) or only some zones (`partial`, for Dev43
  adopted on existing code); absent means `complete`. In partial mode:
  - a zone is specified once its documents exist; `model.md` holds
    only what the specified zones use;
  - a case the human leaves open is a case of its own, saying
    `unspecified` (see `dev43:specification`): no test cites it, and
    the code keeps its existing behavior there;
  - everything else is unspecified, as is.

## Specification: writing constraints

- The specification is closed: the model declares all the data, the
  operations settle every input in every state, the UI gives every
  operation a trigger and every outcome a display. Tests and code are
  derived from it without a question to the human.
- Every future version stays applicable to `docs/`: a commit that
  changes `docs/` updates the future versions it breaks.
- In partial mode, an increment may change existing behavior only
  where `docs/` specifies it. To change other existing behavior, first
  specify its zone in a `specify-existing` increment. Only the human sets the mode to
  `complete`, once no `unspecified` case is left.
- Form, in every document:
  - The top level holds what spans the domains, e.g. the UI, the scenarios, the threat model. What
    several domains use, e.g. shared types, is a domain of its own,
    which they depend on.
  - One title, `# <domain>: <role>`. The domain is the folder's
    domain, e.g. `Accounts`; at the top level, the software's name.
    The role is the file name: `model` for `model.md`, `index` for a
    `README.md`; in a folder of one kind, the section's name.
  - The anonymous section holds what applies to the whole document.
  - Each `##` is one subject: a type, an operation, a page, a call, a
    boundary, a text, a scenario. A type or an operation has the same
    name in every document. No `##` is named `General`.
  - There are no `###` headings and no tables.
- Folders of one kind: a large document is a folder in place of its
  file, `_<kind>/` for `<kind>.md`, once the human chooses it, on the
  agent's proposal. Each file of the folder is titled
  `# <domain>: <section>`, `general.md` `# <domain>: general`. A file
  holds no `##`. Its `README.md`, titled `# <domain>: <kind> index`,
  is the map of its sections: `Sections:`, one file per item, linked.
- Tags and paths:
  - A tag is on every statement of behavior. Where its document says so, a tag nested under a tagged item is
    unique under it. It is written in the project's language, accents
    included: `[générée]`.
  - A technical statement may carry a `!` tag, so that a document can
    cite it.
  - The items of "any of:" or "all of:" carry no tag, since the
    statement above them carries it: an item citing a tag gives its
    path, e.g. `- ./save-click/renamed`.
  - Bindings (route, call, command), inputs and fields carry no
    tag; definitions do, and are tested like any tag.
  - Tests cite paths in a comment; documents cite them as plain text.
  - A scenario is one end-to-end test, cited by its section path; its
    steps carry no tags.
  - A threat of `security.md` is tagged, its path
    `/security/<boundary>/<tag>`; it is covered by the test of an
    abuse scenario whose `Plays:` cites its path, or tagged `!`. Its
    ruling cites the paths of its mitigation, whose tests cover it.
  - A case of `migrations.md` is tagged; it is covered by one test
    from stored data of the earlier form; a released migration and
    its tests are never edited.
  - A limit of `performance.md` is tagged; it is covered on each
    page, run and call it holds for, by one test each citing its
    path, at the level that seeds the sizes; the sizes carry no tag.
  - `design.md` or `_design/`, and `contents.md`, have no tags: the
    human checks the look by eye, and reads the texts against their
    goals, at review; [soundness] checks the mockups against `ui.md`,
    and that every text an interface shows or sends cites its goal.
- Clauses:
  - A section, anonymous or not, holds only clauses. A clause is its
    word on its own line, then a list: `Inputs:`, then
    ``- `visitor: /accounts/model/visitor` ``. A clause of one value
    is still a list. The words of each document are in its rules
    (see `dev43:specification`), in their order, each at most once
    per section.
  - `Statements:` is the generic clause, in any section of any
    document, at any place in it: what no other clause fits, tagged
    or not.
  - One clause per line: a condition, then its outcome. A compound
    condition is a list, "any of:" or "all of:".
- Lists: numbered for the cases of an operation, read in order; the
  keys of a sort; the elements of a page, in display order. Bulleted
  for fields, inputs, invariants, definitions, the conditions of "any
  of:" or "all of:". The lines that continue an
  item are indented. A nested list stays nested: the outcomes of an
  event, the ruling of a threat.
- Keywords: the keywords of the form are in English: the clause
  words, e.g. `Cases:`, and `When`, `Otherwise`, `Effect:`,
  `Result:`, `free`, `unspecified`, `applies`. The content is in the
  project's language.
<!-- UNSURE: local names and definitions split: meaning in reading, syntax here -->
- Local names: a statement that introduces one says what it stands
  for. It stands in backticks, or inside the quotes of a displayed
  text.
- Definitions: a tag, then its signature, under the same name:
  ``- [expired] `expired(session: /model/session, t: time): boolean`: …``
  - Its rule names no input and no state but its arguments. It has a
    value for all of them: its type is `optional` when there may be
    none. One by keys nests one item per key: ``  - `eu`: 5 €;``.
  - A use is a call, alone in its backticks, giving each argument:
    ``When not `expired(visitor.session, now)`.``
  - A dot reaches a field: `visitor.session.user`. A field of the
    state is reached from the name of the state's section, in lower
    case: `state.tasks` at the top level, `accounts.users` in a
    domain. An answer of an interface reads the state after its
    operation.
  - Its name is unique among its domain and the domains it depends
    on. A document calls the definitions of these; at the top level,
    of any domain.
  - A value left open within limits is no definition: a definition
    says whether a value fits, and the effect takes any such value,
    e.g. any `<slug>` such that `free-slug(<slug>, name, state.slugs)`.

## Specification: good practice

- Write the minimum, by the silver rule: a value the human does not
  care about is left free, and said so. Everything else is derived by
  agents, in tests and code.
- State the steps of a computation only when the human would look at
  a result and object to it; otherwise state the properties of the
  result.
- State each statement of behavior as an outcome observable over the
  specified domain; an absence only when a test can observe it.
- An example only where a statement is ambiguous without it, after
  the rules it illustrates.
- Give reasons in your hand-over message.
