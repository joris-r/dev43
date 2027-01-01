---
name: migrate
description: Dev43 migration of a project to the current form, from the last version of Dev43 4, or from an earlier version or beta of Dev43 5. Loaded by dev43:core when the major or minor version of the project's Dev43 trailer is lower than the plugin's, or while a migration is under way; the human may also ask for it, e.g. after an update of a beta. Rewrites the specification, in place or patch by patch in docs_future/, then the tests' citations, and the tests and code of the behaviors the human agreed to simplify.
---

# Migration

Load `dev43:core` first if it is not loaded.

Goal: the specification in the current form, short and closed, the
tests citing it, and the code following it. What the human cares about
is kept. A detail of v4 that would cost much to write in the current
form is not: propose a simpler behavior (see
[Behavior](#behavior)).

## Start

- The migration starts in Pause. If an increment is in progress,
  finish it under the old rules first. No other increment runs until the
  migration ends.
- A project on Dev43 3, or on Dev43 4 before 4.17, first updates to
  4.17 with the Dev43 4 plugin, whose `dev43:migrate` holds those
  steps. How the human installs it, then comes back to the current
  plugin: https://github.com/joris-r/dev43#from-dev43-4.
- Read the [steps](#steps) after the project's version. From a beta of
  the plugin's version, take the points of To 5.0 whose earlier form is
  still in `docs/`.
- When no step applies, tell the human what changed and record the new
  version in your next commit, without an increment.
- Measure the gap: the findings of `check.py spec`, the documents to
  rewrite, and what gives no finding: a form the script accepts but the
  steps change, or a rule whose meaning changed, so that the same words
  now ask something else of the code. Find these by reading `docs/` against
  the steps and "How to read specification" of `dev43:core`. Then propose,
  with the numbers, one of:
  - [In one increment](#in-one-increment), when one session can hold it:
    a few findings, no `ui.md` to rewrite.
  - [By patches](#by-patches), otherwise.
- `Dev43:` keeps the earlier version until the last commit of the
  migration, which records the plugin's. So a fresh session comes back
  here; it reads the trailers of the last commit, and the outline if
  there is one, to know what is next.

## In one increment

One increment of the plan `migrate`, its scope naming the migration, edited
in `docs/`: phases Specification and Tests, and Implementation if a
behavior changes. Its gates: Specification Exploration, if a step or a behavior raises a decision, and
Specification Review, which adds the check [kept](#kept). Then
[Tests](#tests) and [Implementation](#implementation), below.

## By patches

The feature `docs_future/migration-<major>/`, in the form of
[future.md](../specification/future.md). `docs/`, the tests and the code
stay as they are until the landing. The feature holds:

- `BACKLOG.md`: its `## Outline`, one increment per patch then the
  landing, `<n>. Landing: ` with its plan `migrate`; and
  `## Changes of behavior`, one line each: the current path, what the
  software does today, what it will do;
- `<n>.patch`, one per subject. An increment whose patch exists is
  written;
- `paths.txt`, each path of the current `docs/` that a test cites and
  that moves, one per line:

  ```
  # core/operations.md
  /core/operations/sign-in/wrong -> /core/operations/sign-in/refused
  /core/operations/general/manager -> /core/operations/add-member/manager, /core/operations/change-role/manager
  /core/operations/general/one-at-a-time -> none
  /core/ui/header/* -> /core/ui/component-header/*
  ```

  A line of its own wins over a `/*` one. The new path is that of the
  last patch: when a later patch moves it again, change the line.

### The patches

Propose the outline in Planning, in this order, each patch small enough
for one session and one review by the human:

1. `README.md`, `technical.md` and `model.md`, the domains the others
   depend on first;
2. `operations.md` and `migrations.md`, one patch per domain when they
   are large;
3. `api.md`, `outbound.md` and `ui.md`, which calls them: the root, then the
   smallest domain, to try the form, then one patch per domain, or more for a
   large one;
4. `security.md`, `contents.md`, the design and `scenarios.md`.

From a form of 5.0, one patch per domain may suit better, the smallest first,
to try the form: a page shows which operations and cases it lacks, so its
`ui.md`, its `api.md` and its `operations.md` are written together. The first
patch then also has the root, the last one what the top level holds.

Each is an increment of the plan `specify-future`, in a session of its own.
Its gates: Specification Exploration and Specification Review.

- Read only: the current documents it rewrites, `docs/` with the earlier
  patches where they cite it, the feature's `BACKLOG.md`, and the files of
  `dev43:specification` for the documents it writes. Look in the code only
  to answer a question.
- In Exploration, raise the decisions of the steps and the simpler
  behaviors, one at a time, starting with those that shorten the most.
- In Production, `check.py open <feature> <n>`, write the documents,
  `check.py save`. Add the paths that move to `paths.txt`, and the changes
  to `## Changes of behavior`. A statement that moves to a document of a
  later patch goes under `## Lessons`, whole, with the number of that
  patch, which writes it and removes the line.
- Review is that of `dev43:specification`, but for this:
  - Run `check.py spec` while the patch is open. Its findings in the
    documents already rewritten are fixed, but for a path into a document
    a later patch rewrites, or the route of one of its pages. The others
    wait for their patch, and
    [open] and [overlap] are expected then. At the last patch, only these
    two remain.
  - `check.py recite <feature>` passes: each path that a test cites and
    that moved has its line.
  - [soundness] runs once, at the last patch, on the whole of
    `docs/` rendered with the feature: one agent per domain, then one on
    the top level.
  - The check [kept](#kept) runs on each patch.
  - The human reads the new documents as they are, by
    `/dev43:open <feature> <n>`: the diff of a rewritten document says
    little. Hand over the changes of behavior and the marks, not the
    mapping of the paths.

When a subject does not fit the current form, stop: it is a point for the
plugin. Give the human the issue (see `dev43:core`, Final review). Once
the plugin is fixed, correct the patches already written before going on.

### The landing

One increment of the plan `migrate`, its scope naming the migration:
phases Specification, Tests, and Implementation if a behavior changes. The
human reviewed all of it in the patches: no gate but the final review.

- Specification: `check.py integrate <feature>` until no patch is left,
  each written `<Name> done` in the outline. `check.py spec` has no
  finding. A new decision is a late point.
- Tests, then Implementation, as below. The last phase deletes the
  feature, and moves its open points to `docs_future/BACKLOG.md`.

## Behavior

A migration is the time to drop what only describes an accident of the
code: a race, an order nobody chose, a message that lives a little
longer. When a v4 statement is awkward to write in the current form:

- a simpler behavior would do: propose it, with what a user would lose
  and what the specification saves. If the human refuses it, keep the
  behavior, and write it;
- v4 left the case open: take the simplest sensible behavior, the
  code's when it is that simple; mark it if the human would care;
- v4 describes a bug: write the right behavior, on the human's word;
- a need or an improvement that shortens nothing: an entry in
  `docs_future/BACKLOG.md`.

Never change a behavior in silence: each change is agreed by the human,
and listed, in `## Changes of behavior` or, in one increment, in the
commit body.

A line that only gives the form (inputs, types) needs no mark.

## Kept

One more agent check of Specification, in a fresh context (see
`dev43:core`, Agent checks):

- [kept] The earlier documents against the new ones: each statement of
  behavior is kept, is said elsewhere, waits under `## Lessons` for a
  later patch, or is a change the human agreed; the new documents add no
  behavior that is neither agreed nor marked.

Give it the list of the changes agreed.

## Steps

Each step brings `docs/` to the form of the `dev43:specification` skill:
read its file for each document you rewrite. The steps say only where the
earlier form goes. A rule they do not name is unchanged. Changes of the
process alone (gates, the scope of an increment, the checks) need no step.

### To 5.0

Every document:

- Each item of `Statements:` moves to the clause that fits it. One that fits
  none stays there, now the last clause of its section.
- An untagged definition becomes a function, with its tag and signature,
  and its uses become calls. One that only shortens a sentence, or is
  used once, is written out instead.
- A domain named after a document, e.g. `model`, takes another name.
- `- <case>: unspecified.`, in partial mode, becomes a tagged numbered
  case, `When <case>: unspecified.`, with `Unspecified.` in each interface
  running the operation.

`README.md`:

- `overview.md` goes into it: its description, one paragraph, and
  `Non-goals:`. What a domain is for goes to its description, when needed.

`technical.md`:

- It is in the root: the top level in a project without a domain, where it
  stays. With domains, the root is the one that depends on no other, and
  every other lists it under `Depends on:`. Propose it to the human: a new
  one, e.g. `common`, with its `README.md`, or one that already fits. What
  the anonymous section of its interfaces says holds for every domain.
- With one part, no `##`: their content goes to the clauses of the
  anonymous section. With several, one `##` per part, a place that carries
  data, with that data as its description and its `Instances:`. A web
  application has at least a server and the tab of a page; a browser that
  keeps a token is a part too. Programs that share a database are one part.
- `The operations run on …`, or `Runs on:`, goes: `Part:` in each state, each
  `operations.md` and each interface says it.
- `Channels:` is new: per channel, what may happen to a message. Look in the
  code for what the libraries do by default, e.g. a request sent again.
- The test and quality policy goes to `Test levels:`, `Test budget:`,
  `Test rules:` and `Checks:`. `Audit:` joins its `Full:` item.
- `Messages:` goes: the interfaces give the messages.
- A `!` tag stays only on a rule another document cites, under
  `Conventions:` or `Stack:`. What a test can observe through an interface
  moves to that interface.

`model.md`:

- The state has `State:` in place of `Fields:`, usually named after the
  domain, `State` at the top level, `Stores nothing.` when it is empty. In a
  specification already in a form of 5.0, this turns the first section of
  each `model.md`, and leaves one that stores nothing:

  ```
  perl -0pi -e 's/\A((?:(?!^## ).)*^## (?:(?!^## ).)*?)^Fields:$/$1State:/ms' docs/model.md docs/*/model.md
  ```

- With several parts, one state per part, each with its `Part:`. A field of
  the state that is in the browser, e.g. the token of the session, goes to a
  state of the browser. An entity made only to stand for a browser goes.
- A thing with an identity of its own takes `Entity:` in place of
  `Fields:`, and loses its `id` unless something shows or receives it.
  `Values:` becomes `One of:`.
- A field that designates an entity that can be deleted says what becomes
  of it, and each effect that deletes the entity names the change.

`operations.md`:

- `All operations:` and `Shared rules:` go. A condition becomes a
  definition of `model.md`, called by a guard in a case of the same tag in
  each operation. What only checks the type of an input goes: the type
  says it, and the interface answers. An effect several operations share
  becomes an operation that they run.
- `Then:` goes: each effect moves into the cases it follows.
- A case is `When <condition>`, then its `Effect:` and `Result:`. "refused"
  goes: a case without effect refuses, and its message is in the
  interfaces.
- The caller and `now` become inputs.
- With several parts, `Part:` or `Default part:` in the anonymous section. An
  operation that changes the data of two parts is split: one operation per
  part, the second run by an interface of its part on the answer, or on a
  time. One that speaks of every browser no longer does: the token a browser
  keeps names nothing any more, and its next call says so.
- An operation whose answer may be lost, called again, answers something
  true: propose a case, e.g. `[held]`, where it would refuse.
- What a `ui.md` shows of the state without an operation reading it needs
  one, its cases saying who may; several sections may share it. Look for
  these in the current `ui.md` now: [kept] does not see them.
- `HTTP:` becomes the `Call:` of `api.md`; `Trigger:`, a call of `api.md`
  with its `Trigger:`; `Command:` of a `ui.md`, a `Call:` of `api.md`.
- An operation run once on stored data, `Trigger: once`, becomes a
  migration of `migrations.md`: its `Trigger:` becomes `Earlier:`,
  chained by `After:`. What it applied from another operation is written
  out. This is a change of form, so the rule that a released migration is
  never edited does not stop it.
- An email or a call an operation sends becomes a send of `outbound.md`,
  `After:` its case. A send that fails no longer refuses the operation:
  a case that relied on it, e.g. `[not-sent]`, is a change of behavior to
  propose, the screen offering to send again instead.
- `Extends:`, for the operation of another domain with the same name,
  becomes `Refines:`, which lists every case. Otherwise it goes: its cases
  become the operation's own guards. An operation run by nothing, there
  only to be extended, is deleted; the threats citing its cases cite the
  case of each operation.

`ui.md`:

- Each `##` is a `Page`, a `Dialog` or a `Component`, and its path takes
  that word. The rest is rewritten, not converted: `Shows:` to `View:`
  and `Rules:`, each of `Actions:` to an event, a `###`, `Reads:` to a call
  on arrival.
- With several parts, `runs <operation>` of another part becomes `calls`, the
  call of its `api.md`, in the triggers too, and gives only what the page
  has: the session and `now` come from the `Default inputs:` of `api.md`.
  A run of its own part has no `Failure:`. Each `disabled while a run of`
  becomes `a call of`.
- What holds for every section goes to the anonymous section: `Rules:`,
  `Default outcomes:` and `Default failure:`. With a `ui.md` per domain,
  what holds in all of them, e.g. the generic error, goes to that of
  the root.
- An outcome takes the tag of the case it answers.
- `Mockup:` goes: a mockup takes the name of its section.
- `<area> shows ./<element>` becomes `shows only`, naming the children
  shown, without those that wait for a value, e.g. an error message.
- A refresh on `close of <dialog>`, after a call of the dialog, becomes a
  follow-up of that call.
- When the server renders the pages and their calls serve them only, `api.md`
  lists each call by its `Runs:` alone, its route and its format left free.
  What holds for every call, e.g. one from another site is refused, goes to
  its anonymous section; the status of a page, to the `Rules:` of `ui.md`.
- For such pages, a channel says that the answers to the calls of `arrival`
  come with the page, and, if so in the code, that the answer to a change
  brings the refresh that follows it. The events concerned take
  `Failure:`, `[!<tag>]`, `nothing: the answer comes with the page`.
- There, each page loaded is a new instance. Look for an event that follows an
  outcome of the page before, a `the last …` or an `across pages`: what
  carries it in the code, e.g. the session on the server, goes to a state of
  `model.md`, read by an operation the new page calls; or to the route.

`api.md` and `outbound.md`: what holds for every call goes to the anonymous
section, `Format:`, `Invalid:` or a clause `Default ...:`. With several
parts, the `api.md` of a part has every call the others make, and a call from
a part without a screen to another is a send or a fetch of `outbound.md`.

`performance.md`: a limit is on pages and calls, no longer on runs; `Load:`
is optional.

`protocols.md` is new and optional. A rule the migration would drop because
no document had a place for it, e.g. how the code keeps an invariant under
requests at the same moment, goes there if the human wants it kept.

`security.md`:

- `Actors:` moves to the anonymous section, once each, with its `Trust:`.
  Each boundary has `Exposes:`, from what its `Actors:` and threats said.
- Each pair of `Exposes:` without a threat or trust is an open point, for
  the human.

`contents.md`, the design, `scenarios.md`:

- A text given word for word in `contents.md` moves to the element of
  `ui.md` or the send of `outbound.md` that shows it, tagged. A section
  left with nothing else goes, and the document with its last section.
- `Structure:` and what binds in `Example:` go to `Constraints:`. The
  values a text shows go to the interface.
- `design.md` with mockups becomes `_design/general.md`, its rules under
  `Look:`.
- `Threat:` becomes `Plays:`.

`docs_future/`:

- An increment of shape `direct` becomes `code-only`.
- A feature other than the migration: its patches no longer apply.
  Before the landing, `check.py render` it in a temporary folder; after
  it, write each patch again from there.

### To 5.1

`check.py spec` lists most of what this step changes, and each finding says
what is expected. The points below say what it cannot: what to write, what
the human decides, and what gives no finding. No path moves, unless a
finding makes you rename a section or remove a tag, or the human chooses to
go [without a domain](#without-a-domain).

Every document:

- A clause or an item now required says what is true today: read it in the
  code or in the rest of `docs/`, e.g. `Initial state:`, whose tag gets a
  test. Ask the human for what only they know: the `Non-goals:` of the top
  level, and the sizes and times of `performance.md`.
- Optional: a statement bent to a clause that does not fit it, or left out
  for having none, goes under `Statements:`, the last clause of its section.
  One that moves within its section keeps its tag, so its path.

`technical.md`:

- `Checks:` has only `Full:`, `Impacted:` and `Release:`: any other item joins
  the one whose command runs it. What is a rule on the tests goes to
  `Test rules:`.
- The tag that each item of `Channels:` takes starts with `!`: it asks for no
  test.

`model.md`, without a finding: read each `Definitions:` and `Invariants:`.

- A definition that calls itself, directly or through others, does so on a
  strictly smaller argument. When it goes from an entity to another, e.g. from
  a folder to its parent, an invariant that does not call it says why this
  ends. Without one, propose the invariant to the human: each operation then
  has to keep it, and it has its test.
- An invariant of a type, neither an entity nor a state, that calls a
  definition taking or returning a value of that type, gives it the fields
  instead: `valid-slot(start, end)`, not `valid-slot(slot)`. The signature
  and the other calls of the definition follow.

`ui.md`:

- `No answer:` becomes `Failure:`, and `Default no answer:` becomes
  `Default failure:`. The rules, the tags and the paths stay, so no test
  changes:

  ```
  find docs \( -name 'ui*.md' -o -path '*/_ui*/*.md' \) -exec sed -i -E 's/^No answer:$/Failure:/; s/^Default no answer:$/Default failure:/' {} +
  ```

- A `Failure:` under a run without a fetch goes, with its tests: such a run
  always has its answer.
- A call whose `Failure:` is `nothing: ...`, and whose section of `api.md`
  has a fetch, gets the outcome of its failed fetch, tagged with the
  `Failure:` of that section: in the event, or once in the
  `Default failure:` of `ui.md`.
  `check.py spec` lists them. What the page then shows is a decision of the
  human, and has its test.
- The same for each item of `Invalid:` in `api.md` that may refuse such a call
  to this page, with or without a fetch: its outcome has the tag of the item.
  The script does not list these.
- Optional: a failure turned into a value only so that the page could show it
  becomes this outcome. So does a case that only refuses a value the page
  cannot check, e.g. an unreadable file: it becomes an item of `Invalid:` in
  `api.md`, and an outcome of `Failure:` in `ui.md` with its tag.
- Optional: a trigger or an effect bent to a usual wording, or marked for
  having none, is written in plain words.

`docs_future/`, the features other than the migration:

- Their patches take the same rename, in the same commit:

  ```
  find docs_future -name '*.patch' -exec sed -i -E 's/^([ +-])No answer:$/\1Failure:/; s/^([ +-])Default no answer:$/\1Default failure:/' {} +
  ```

- Then, before the other changes of this step, `check.py render` each feature
  in a temporary folder; after them, write again from there each patch that no
  longer applies. The findings of `check.py spec` on a patch are fixed in it.

#### Without a domain

Optional: a project whose only domain is `common` may do without it, and then
each path is shorter, `/common/technical/server` becoming
`/technical/server`. Propose it to the human with the number of citations it
changes, in the same increment or a later one. Nothing else asks for it, and
a project with other domains keeps its root.

- Before, `check.py render` each feature of `docs_future/` in a temporary
  folder.
- Each document of `docs/common/` moves to `docs/`, `# Common:` in its title
  becoming the name of the software. When `docs/` has the document already,
  the two are merged, by hand: a section or a tag in both keeps one meaning,
  or is renamed.
- `docs/common/README.md` goes: the top level lists its documents, and loses
  `Depends on:`.
- The paths change in the specification, the tests and the patches:

  ```
  git grep -lz /common/ -- docs docs_future '*test*' | xargs -0 perl -pi -e 's{(?<![\w./-])/common/(?=(technical|model|operations|migrations|ui|api|outbound|protocols|security|performance|contents|design|scenarios)\b)}{/}g; s{docs/common/}{docs/}g if $ARGV =~ /\.patch$/'
  ```

  Read its diff: a test may hold a URL of the same form. A comment of the
  code that cites a path changes too.
- Then render each feature again: only the move differs from before. Write
  again each patch that no longer applies, e.g. one that changes
  `Documents:` or `technical.md`.

With other domains, when `common` holds only `technical.md`, tell the human:
what the domains share, e.g. a domain of types, may join it.

## Tests

As in `dev43:tests`, but for this:

- By patches, start with `check.py recite <feature> --write`, once: it
  rewrites each citation that has one new path, and lists the others.
  For these, read the test and cite what it checks. In one increment,
  rewrite them by hand.
- A test changes only its citations, unless it checks a changed
  behavior: then it follows the new statement. A test whose statement is
  gone, and that checks nothing else, is deleted.
- When a refusal becomes a success, search the tests by its message and by
  the route of its call too: one may use it to set up its state, without
  citing it.
- Each tag without a test gets one. On a changed behavior, it fails
  before Implementation. On any other, it passes on the current code; one
  that fails is a counterexample, to raise to the human.
- When the work is too large for one context, several testers share
  the phase, one domain each, one after the other, the top level last.
  Each checks its own part, then commits it as
  `[<increment>] Tests (<domain>)`, Next still `Tests`, the body listing
  the citations left to the others; the first also commits what `recite`
  rewrote everywhere. A fresh session reads in these commits which domains
  are done. The last one runs the checks of the whole phase and makes the
  exit commit.
- The checks [faithful], [cases] and [level] apply only to the new and
  changed tests, with one more agent check:
  - [citations] Each citation chosen by hand names what its test checks.

  A gap in the coverage of existing tests is proposed as an entry in
  `docs_future/BACKLOG.md`.

## Implementation

Only for the changed behaviors, or when a new test fails and the human
decides the code is wrong: as in `dev43:implementation`. The code that
only served a dropped behavior goes with it.

## Exit

The final review (see `dev43:core`, Final review). Hand over also:

- the changes of behavior, each with how to see it;
- the rules of the project's `CLAUDE.md` that name something gone (a
  clause, a document, a path); the human rewords them.

The last commit records `Dev43:` the plugin's version.
