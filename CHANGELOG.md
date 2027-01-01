# Changelog

Every released version of the Dev43 plugin, newest first. A major
version changes what a project following Dev43 looks like; the
versions under it refine the rules. The commit of each release holds
the details.

## 5: a precise form for every document, and software in several parts

Impact: every document of the specification is rewritten to a form with
its own clauses and a stated meaning; the software may be described as
several parts, e.g. a page and its server, that work together only by
messages. The human reviews the specification and tries the software;
Tests and Implementation run in agents with a fresh context. Projects on
4.17 migrate with `dev43:migrate`, in one increment or by patches; an
earlier project first goes to 4.17, see
[From Dev43 4](README.md#from-dev43-4).

### 5.1: domains optional, and plain words in the form

- 5.1.1 (2027-01-01): in a `.py` test file, `check.py` no longer takes a
  `#` or a `//` inside a string for a comment.
  - a docstring cites nothing: a path that one cited by a line starting
    with `*` or `#` is now reported without a test; cite it in a comment.
- 5.1.0 (2027-01-01): a small project needs no domain; what fits no
  clause is written in plain words, under `Statements:`; `check.py`
  checks 19 more rules of the form. Run the migration step To 5.1.
  - to change in an existing project, `docs_future/` included:
    - `ui.md`: `No answer:` becomes `Failure:`, and `Default no answer:`
      becomes `Default failure:`; a run without a fetch has none; a
      call that does `nothing` on a failure has an outcome for its failed
      fetch, and for each refusal this page may meet;
    - clauses and items now required, e.g. `Initial state:`, `Non-goals:`,
      the sizes and times of `performance.md`;
    - `technical.md`: `Checks:` has only `Full:`, `Impacted:` and
      `Release:`; each item of `Channels:` has a tag;
    - `model.md`: an invariant of a type calls no definition on that type;
      a definition that calls itself does so on a strictly smaller
      argument.
  - domains: the root replaces the domain `common`: the top level when
    there is no domain, else the one domain that depends on no other,
    whatever its name. `/dev43:init` creates `docs/technical.md`, without
    a domain; the migration offers to go without one when `common` is the
    only one.
  - every document: `Statements:`, the last clause of any section, takes
    what has its place in no other clause.
  - `model.md`: a definition may call itself, and a type may use itself.
  - `ui.md`: a trigger, an effect or a value shown may be in plain words;
    an item of an event may have a condition.
  - process:
    - the shapes become typical plans, a starting point, and
      `Dev43-Shape:` goes from the commits;
    - a return goes to the agent of the phase done again, so the one that
      writes the code never corrects a test;
    - an abandon keeps only entries of the backlogs;
    - the index is the human's only during Review;
    - a new patch version is recorded without an approval;
    - a small late point found in Tests joins the phase, whose Review
      becomes a gate;
    - a supervised run stopped within an increment goes on with the human.
  - agent checks: the definitions are checked one by one for a rule
    without hidden input, a value in every case, and an end to their
    calls; the sentences in plain words are checked; the code is checked
    for atomic operations.
  - tests: what to test is said for `api.md`, `outbound.md`, an outcome
    and a default.
  - `check.py`: computes the root, and stops without exactly one; the new
    checks cover the indexes, the required clauses and the interfaces.
  - `docs/examples/`: 01, 02 and 04 without a domain; 03 shows a failed
    email on screen, as a protocol.
  - renamed, without a change of behavior:
    - the step Verification: Review;
    - the phase agents: the tester and the implementer, two of four roles
      with the specifier and the reviewer; an increment without
      supervision is in the direct mode;
    - the agent checks [protocols]: [protocol-code]; [contents]:
      [text-cited], [text-truth] and [text-values].
  - documentation of Dev43 itself, rewritten in two parts:
    - [docs/README.md](docs/README.md), the goal, the two rules and the
      principles, replaces `process_principles.md`;
    - [docs/process/](docs/process/README.md): the state of an increment,
      its transitions, and how the artifacts are made; `future.md` goes;
    - [docs/specification/](docs/specification/README.md): each document
      has its syntax, well-formedness, semantics and advice; `checks.md`
      and `patterns.md` go.

### 5.0: the first version of the form

- 5.0.0 (2026-12-29): the form of the specification is described in
  [docs/specification/](docs/specification/README.md), and every document
  follows it. Run the migration step To 5.0.
  - every document: `Statements:` goes, each statement has a clause that
    fits it; a section may start with a description; a definition is a
    function with a signature, used by a call; what the specification
    does not say is either free or a defect, by stated rules.
  - `README.md` takes the content of `overview.md`, which goes.
  - the domain `common`, always there: every domain depends on it, it holds
    `technical.md`, and its interfaces hold for all.
  - `technical.md`: the parts of the software, their `Instances:` and the
    `Channels:` between them; test levels, budget and checks.
  - `model.md`: `State:`, one per part, `Entity:` and `One of:`; what
    becomes of a field that designates a deleted entity.
  - `operations.md`: numbered cases, each with its guard, `Effect:` and
    `Result:`, in place of `All operations:`, `Shared rules:` and
    `Then:`; `Refines:` in place of `Extends:`; the caller and `now` are
    inputs; an operation is of one part.
  - new documents: `migrations.md` for stored data, `api.md` for the calls
    into the software, `outbound.md` for those it makes, `performance.md`
    and `protocols.md`, both optional.
  - `ui.md`: pages, dialogs and components, their elements, then their
    events, each with its trigger, its outcomes and what happens without
    an answer.
  - `security.md`: a closed threat model, `Exposes:` pairs assets and
    actors, and each pair has a threat or trust.
  - `scenarios.md`: numbered steps; `Plays:` cites the threats an attack
    plays.
  - `contents.md` and the design: `Constraints:` and `Look:`; one mockup
    per section of `ui.md`, that binds what an eye sees.
  - core: how to read each document; Tests and Implementation each run in
    a phase agent, whose messages are relayed word for word; an agent
    check judges by reading and writes no code; the phase Direct and the
    shape `direct` go, `code-only` covers them; the shape `migrate`; the
    first increment has every gate; the final review ends with `points`
    and `next`.
  - specification: one file per document, read before writing it.
  - soundness: the checks grouped by document, with new ones on
    migrations, calls between parts, protocols, scenarios, threats,
    technical rules and performance.
  - tests: [passing], a new test that passes already is not vacuous.
  - implementation: [added], [texts] and [look], no behavior beyond the
    specification, the texts and the look as specified.
  - supervise: the run pauses only to change a decision the human
    approved; the human reviews the other rulings at the end.
  - `/dev43:close` closes an open patch without saving it; `open` stages
    the patches before the opened one, so that `git diff` shows it alone.
  - `check.py`: checks the form of every document; `impacted` lists the
    tests a change touches, `recite` moves their citations in a
    migration, `close` is new; `render-legacy` goes.
  - `/dev43:init` asks the name of the software and creates
    `docs/common/`.
  - migrate: step To 5.0; the steps before 4.17 go.
  - `docs/examples/`: the two examples rewritten, and three new: room
    booking, shipping, and a canteen in three services.

## 4: a closed specification, checked by agents

Impact: the specification moves from `spec/` to `docs/`, organized by
domain into model, operations, UI, design, contents and scenarios;
every statement carries a tag, every test cites paths. Agents check
each phase in a fresh context; the human reviews the specification.
Projects on Dev43 3 migrate with `dev43:migrate`.

### 4.17: readable paths

- 4.17.0 (2026-12-17): a tag of the anonymous section has the path
  `/<file>/general/<tag>`; each file of a folder `_<kind>/` is one
  section of `<kind>.md`, at the same path. Run the migration step
  To 4.17.
  - core: the segment `general` of the anonymous section.
  - specification: no `##` is named `General`; `_<kind>/` splits
    `<kind>.md`, one section per file titled with its name, the
    anonymous section `general.md`; the human chooses the form.
  - `check.py`: [paths] reports a path defined twice and a `##` named
    `General`; [form] a `##` in a file of `_<kind>/` and a kind in both
    forms; the changed operations read `_operations/` and list the
    anonymous section as `/operations/general`.
  - migrate: step To 4.17 rewrites the paths of the anonymous
    sections and of the folders.
  - `docs/examples/` cite `/operations/general/<tag>`.

### 4.16: normalised documents

- 4.16.0 (2026-12-17): every document of the specification has one
  form: a title from its path, an anonymous section for the whole
  document, `##` subjects, and clause words followed by lists. Run the
  migration step To 4.16.
  - specification: the Form, and the clause words of each document;
    `## General` of `operations.md` becomes `All operations:` and
    `Shared rules:`, `## Initial state` the clause `Initial state:`;
    `ui.md` names each mockup under `Mockup:`; `cli.md` and `web.md`
    rewritten to the form.
  - core: a tag of the anonymous section has the path `/<file>/<tag>`;
    a threat `/security/<boundary>/<tag>`.
  - `check.py`: the new check [form]; [paths] checks the `Mockup:`
    files and the tags of an anonymous section; `Depends on:`,
    `Extends:` and `Trigger:` read as lists; a change of the anonymous
    section of `operations.md` is listed as `/operations`.
  - soundness: [initial], [design], [threats], [access] and [applies]
    name the new form.
  - migrate: step To 4.16 rewrites the documents, the patches of the
    features and the citations of the tests; no decision changes.
  - `docs/examples/` rewritten to the form.

### 4.15: a case changes only the state of its domain

- 4.15.0 (2026-12-17): a case changes only the state of its domain; a
  dependent domain adds its effects by extending the operation.
  - specification: the rule, in the Layout of `operations.md`.
  - soundness: [state] checks that every value an operation changes
    is of its domain.
  - principles: each domain holds its data and the operations that
    change it.
  - migrate: step To 4.15 moves each effect on another domain's state
    into that domain's operation, or merges the domains.

### 4.14: configurable specification and future folders

- 4.14.0 (2026-12-11): `.dev43.toml` at the project root may declare
  the folders of the specification and of the future features; without
  it, `docs/` and `docs_future/` as before. No migration step.
  - `check.py`: the project root is the nearest folder holding
    `.dev43.toml` or `docs/`; `tests` skips the declared folders.
  - core: `docs/` and `docs_future/` in the skills name the declared
    folders.
  - `/dev43:init` asks where the folders go, and writes `.dev43.toml`
    for a layout other than the default.

### 4.13: one patch per increment of a feature

- 4.13.1 (2026-12-09): `check.py spec` reports a `(not testable)` left
  in `docs/`, even across a line break.
  - [not-testable], cited by the migration to 4.12.
- 4.13.0 (2026-12-07): a future feature is its `BACKLOG.md` and one
  git patch of `docs/` per increment, in place of the `×`/`…` form
  and `(part)` sections; `/dev43:open` and `/dev43:save` edit a patch.
  - `check.py`: `open`, `save`, `integrate`, `render --to`;
    [overlap] applies the patches in order, [outline] matches patches
    and entries, [open] flags an open feature; the checks of `docs/`
    run after each patch.
  - An outline entry gives its goal, not its sections.
  - The migration to 4.13 turns each feature into its patches.
  - A changed security context brings back each `Accepted:` ruling
    for the human, with an Exploration gate.
  - One mark at the top of a test file covers its mechanical renames.

### 4.12: tags that no test cites

- 4.12.0 (2026-12-05): a tag starting with `!` marks a statement no
  test cites, in place of `(not testable)`; a technical statement may
  carry one, so that a document can cite it.
  - [coverage] reports a test that cites a `!` tag.
  - The migration to 4.12 turns each `(not testable)` into a `!` tag.
  - A future specification adds a blank line only before an added
    line; an existing `###` heading is context in its section.

### 4.11: a word after each tag, rendered future versions

- 4.11.0 (2026-11-30): a tag is followed by a word, checked as
  [tag-start]; `check.py render` applies a feature to `docs/`, and
  [soundness] checks that version and that no threat is missing.
  - future.md: `× ## Name` removes a whole section; `…` is not context
    in a code block the feature adds; a `_design/` file replaces a
    whole mockup; `(part)` may start the line after its path.
  - [soundness] coverage walks only the reachable pairs, the change's
    pairs at Verification.
  - Framing asks only the security context and leaves `security.md`
    empty; each feature proposes its threats once its model and
    operations are agreed.
  - A shared UI component goes at the top level or in the lowest
    domain.
  - An existing heading with nothing under it is in no increment of
    the outline.
  - Every test file, verifier included, has `test` in its path.
  - `check.py` runs from any folder of the project, and fails without
    `docs/`.
  - The migration to 4.3 states which refusal comes first across the
    `## General` sections of several domains.

### 4.10: threats read without their paths

- 4.10.0 (2026-11-24): a threat's `Mitigated:` says how in a few
  words, one nested item per path; `Accepted:` states what the
  attacker still gets; a shared mitigation is a rule of `## General`.

### 4.9: rules of General applied by cases, threats by boundary

- 4.9.1 (2026-11-24): a threat across several boundaries is split
  into one per boundary; the migration to 4.9 unifies the tags of a
  same statement, with the human.
- 4.9.0 (2026-11-24): a rule of `## General` shared by several
  operations is applied by a tagged case in each; the threats are
  grouped by boundary, their ruling in `Mitigated:` and `Accepted:`
  items; [soundness] checks both.

### 4.8: security in the specification

- 4.8.1 (2026-11-23): an outline may list a section `(part)` in
  several increments, each writing a closed intermediate version in
  `docs/`; the last one integrates the rest.
- 4.8.0 (2026-11-22): a threat model, `docs/security.md`, with abuse
  scenarios and the [security] check; `design/` becomes `_design/`, and
  the scenarios may live in `_scenarios/`.

### 4.7: agent checks before each exit commit, test levels

- 4.7.3 (2026-11-20): in the last phase, the final review takes the
  place of the Verification gate, before the exit commit.
- 4.7.2 (2026-11-17): a done increment stays in its outline as
  `<Name> done`, so that the numbers of the increments stay stable.
- 4.7.1 (2026-11-16): an increment of an outline that changes no
  specified behavior gives its shape and its work instead of
  sections, and [outline] checks it.
- 4.7.0 (2026-11-16): every phase runs its agent checks before its
  exit commit, and a gate is the human's review only; lessons and
  points for the human take one line and leave once used; the Tests
  phase finds the tests to update by the changed text too; a
  statement is tested once, at the cheapest level that observes it,
  and `technical.md` names the levels.

### 4.6: sent texts, migration between minor versions

- 4.6.0 (2026-11-15): a text an operation sends has its own section
  of `contents.md`, cited by its case; projects on an earlier minor
  version of Dev43 4 migrate with `dev43:migrate`; check.py reads
  Extends, the outline's citations and the French section names.

### 4.5: ordered cases and Then:

- 4.5.0 (2026-11-14): under `Cases:`, a numbered list means ordered
  cases; `Then:` holds the statements after given cases or after no
  refusal; `## General` applies before the cases.

### 4.4: contents and mockups

- 4.4.1 (2026-11-14): check.py reads tags on numbered items.
- 4.4.0 (2026-11-13): one subject per increment; `contents.md` holds
  the authored text; one mockup per UI element; tags in the project's
  language.

### 4.3: a closed specification

- 4.3.4 (2026-11-10): existing code, migrate and supervise follow the
  closed specification; an open case is stated as `unspecified`.
- 4.3.3 (2026-11-10): the Specification agent check runs before its
  exit commit, gate or not; [outline] check; planning covers stored
  data and its migration.
- 4.3.2 (2026-11-10): an agent checks that the code handles every
  state and input of each case, not only the values its tests use. An
  Amendment made during Implementation passes the Specification
  checks, soundness included.
- 4.3.1 (2026-11-10): what a test establishes, by kind of statement; a
  test checks nothing the specification leaves free.
- 4.3.0 (2026-11-10): the specification is closed: all the data, every
  input settled in every state, every outcome displayed. Inputs,
  Cases, Initial state, Trigger; soundness obligations [initial],
  [partition], [determined], [migration] and the coherence checks.

### 4.2: soundness

- 4.2.3 (2026-11-10): the model states what holds; how a value comes
  is an operation.
- 4.2.2 (2026-11-10): the final review comes before the last exit
  commit.
- 4.2.1 (2026-11-10): the CLAUDE.md template links the plugin
  repository.
- 4.2.0 (2026-11-10): `dev43:soundness`, after the proof obligations
  of the B method, in a fresh context.

### 4.1: fixes from the first migration

- 4.1.4 (2026-11-10): [placement] check; principles on checks and
  traceability.
- 4.1.3 (2026-11-10): the human reviews a change of behavior before
  tests and code build on it.
- 4.1.2 (2026-11-10): paths transliterate accents.
- 4.1.1 (2026-11-10): an agent check ends: a finding is fixed or
  disputed, and after three rounds the human decides.
- 4.1.0 (2026-11-09): fixes from the first migration; refusal messages
  specified only when `technical.md` says so.

### 4.0: docs/ layout and traceability

- 4.0.0 (2026-11-09): `docs/` layout and traceability, future
  specifications with outlines, marks, agent checks, the line of
  responsibility, supervised increments, `dev43:migrate`, check.py.
  Integration phase removed.

## 3: gates follow the impact

Impact: each increment starts with a plan from an impact analysis, which
sets its gates; the agent commits the other phases itself. The process
state lives in commit trailers, no longer in `spec/STATE.md`, and the
history is never rewritten.

- 3.0.0 (2026-11-02): `dev43:planning`; gates follow the impact;
  `Dev43-*` trailers; wip commits replace the stash; small changes
  edit `spec/main/` in place.

## 2: existing code

Impact: Dev43 applies to existing code, with a partial specification
that grows zone by zone, and the first increment frames the project
through a trivial feature instead of a separate Initial Framing.

- 2.1.0 (2026-11-02): the direct shape covers small code changes
  outside the specification; tests are found by entry point; the
  principles reduced to context and principles.
- 2.0.0 (2026-10-27): partial specification and the specify-existing
  shape; framed first increment.

## 1: the process as a plugin

Impact: the four phases, Exploration, Production and Verification,
traceability from rules to tests, and git as the record, packaged as
Claude Code skills and refined from test runs and project retros.

- 1.6.0 (2026-10-27): narrower dependency tags; retro notes file
  dropped; README for newcomers.
- 1.5.0 (2026-10-26): the refactoring shape becomes code-only.
- 1.4.0 (2026-10-25): the rules move from the project's CLAUDE.md to
  `dev43:core`; increment shapes and Pause; citations match names
  ignoring case; Integration test run dropped.
- 1.3.0 (2026-10-24): behavior rules are observable outcomes; folded
  gates; "going further" in the retrospective.
- 1.2.0 (2026-10-23): refactoring increments, retrospective, abandoned
  increments.
- 1.1.0 (2026-10-21): Next in STATE, stash on return, backlog, Idle;
  MIT license.
- 1.0.0 (2026-10-20): first release, renamed from Dev-4-3.
