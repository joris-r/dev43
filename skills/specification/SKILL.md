---
name: specification
description: Dev43 Specification phase and the writing rules of the specification. Use when the plan of the increment reaches the Specification phase, and in any other phase before adding to the specification, e.g. a late point or an Amendment. Produces the change of the specification, in docs/ or in docs_future/<feature>/.
---

# Specification

Load `dev43:core` first if it is not loaded.

Goal: a change of the specification for one increment, closed and
minimal, approved by the human: in `docs/`, or in
`docs_future/<feature>/` for the plan `specify-future`.

Outside the Specification phase, only Writing, below, and the checks of
Review apply, on what you add.

## Exploration

Approach the subject gradually: the model first, then the operations,
then the interfaces, then the technical decisions if any.

- Read what the change touches: `docs/`, `docs_future/`, the code, the
  tests, and the earlier decisions on the topic. Search the web when
  the topic needs it.
- Read the file of each document you will change (see Writing): some
  list points to raise with the human.
- Keep to the subject of the plan: propose another subject as a backlog
  entry. If the plan no longer fits, propose another (see
  `dev43:planning`). On a return, keep the slug and amend the existing
  change.
- Agree with the human on the name of a new domain, document or type.
- An increment of a feature has its decisions settled by the future
  specification: raise only what moving it into `docs/` reveals.
- If a point needs evidence, or the human wants to see something first,
  build a throwaway preview outside the repo, e.g. in a `git worktree`.
  Delete it when Exploration ends.

Read and follow also, next to this skill:

- [framing.md](framing.md), on the first increment of a project, or when
  the increment changes its purpose, stack or conventions;
- [existing.md](existing.md), when the plan is `specify-existing`;
- [future.md](future.md), when the change touches `docs_future/`.

## Production

By typical plan:

- Most of them: edit `docs/` in place. Rewrite the affected passages so
  that they read as one document.
- An increment of a feature: `check.py integrate <feature>` applies its
  patch to `docs/` and deletes it; resolve any conflict marker or `.rej`
  file, keeping the decisions of both sides. In the outline, replace the
  increment's text by `<Name> done`, so that the numbers stay stable; an
  increment without a patch does only that, in its first phase. The last
  increment deletes `docs_future/<feature>/`, moving any open lesson and
  the points kept for the human to `docs_future/BACKLOG.md`.
- `specify-future`: write or update `docs_future/<feature>/`; or delete
  it, for an abandoned feature.

A change of `docs/` also fixes the patches of the features it breaks, as
[overlap] lists them.

## Writing

Tests and code are derived from the specification by agents who cannot
ask: what it does not say is lost, and what it says binds them.

- **Closed**: the model declares all the data, the operations say
  all that may change it, the interfaces give every outcome an
  answer.
- **Minimal**: a line stays only if the specification would be open
  without it, or if the human would care about another choice (silver
  rule). A value the human does not care about is left open, and said
  so.
- **Observable**: state behavior as an outcome a test can observe, and
  an absence only when a test can observe it. State the steps of a computation only when the human
  would look at a result and object to it; otherwise its properties.
- **Once**: each statement has one place. Elsewhere, cite its path.
- No reasons: they go in your hand-over message and the commit body. An
  example only where a statement is ambiguous without it.

The forms below and in the files of the documents carry the meaning
`dev43:core` gives them. They help say things, and do not limit what may be
said:

- the clauses, the tags, the paths, the types and the cases are fixed;
- the wordings a clause proposes are the usual ones: use one when it says
  what you mean, do not bend the subject to it;
- anything else that has its place in the clause goes there in plain words,
  precise enough to test, without a mark.

What has its place in no clause goes under `Statements:`, the last clause of
any section, in plain words precise enough to test, with a tag as any other.
It needs no mark for that. List each one in your hand-over, since the script
prints nothing. It is also a plugin point for the retrospective (see
`dev43:core`, Final review): a clause may be missing.

### Documents

A document exists only when needed; `technical.md` in the root (see
`dev43:core`, How to read specification) and `security.md` at the top level
always. Before writing in a document, read
its file, next to this skill:

- [model.md](model.md): the data, what is always true of it;
- [operations.md](operations.md): how the state may be read and changed;
- [migrations.md](migrations.md): stored data of an earlier form;
- [ui.md](ui.md): what a person sees and does;
- [api.md](api.md): calls into the software;
- [outbound.md](outbound.md): calls the software makes;
- [protocols.md](protocols.md): the study of an algorithm whose actions may
  overlap or fail;
- [technical.md](technical.md): how it is built and tested, and its parts;
- [security.md](security.md): the threats and their ruling;
- [performance.md](performance.md): sizes, load and response times;
- [contents.md](contents.md): the goals of the texts;
- [design.md](design.md): mockups and look rules;
- [scenarios.md](scenarios.md): user journeys and attacks, as end-to-end
  tests.

To write a specification from nothing, read also a complete one:
[cli.md](cli.md) for a command line, [web.md](web.md) for a web
application.

Where a statement goes:

- What is true of the data in every state: the model. What depends on
  a call, its conditions included: an operation. How a call arrives and
  what is answered or shown: an interface. What a test can observe at a
  reasonable cost is in the document of its interface, never in
  `technical.md` nor the design. What no test observes: `technical.md`.
- Without a domain, everything is at the top level: a small project starts
  so. With domains:
  - what concerns one domain: in that domain;
  - what spans domains: the top level;
  - what every domain shares and that names nothing of another than the
    root, e.g. how the software is built, shared types, how every dialog
    closes: the root;
  - what only some domains use: a domain of its own, which they depend on.
- A new domain is a deliberate choice: agree with the human, in Exploration,
  on how the project is organised, i.e. its domains, what each holds, and
  which one is the root. A domain that would hold only `technical.md` is
  rarely worth it.
- With the first domain, the top level is no longer the root: `technical.md`
  moves to the new root, with what the domains share. The paths change
  wherever they are cited, the tests and the patches of `docs_future/`
  included. The rest may stay at the top level. The defaults of the
  interfaces of the root then hold for every domain.
- A domain cites only itself and the domains it declares under
  `Depends on:`, with no cycle, never the top level.

`README.md` has a description, `Non-goals:`, `Depends on:`, `Documents:`,
in this order. The first two always at the top level, in a domain only
when needed. A domain or a document is one item, linked, then its role:
`- [/time](../time/README.md): instants and dates.` The top level
depends on every domain. With domains, exactly one lists no domain, the
root, and every other lists it.

- The description says who the software is for and which need it meets. A
  rule it sums up is stated in its document.
- `Non-goals:` lists only the needs the human ruled out that a reader would
  expect. Add or remove one only on the human's word.
- A domain does not take the name of a document, e.g. `model`.

### Form

- The title is `# <domain>: <role>`: the domain's name, or the
  software's at the top level; the file name without `.md`, or `index`
  for a `README.md`.
- Each `##` is one subject. A type or an operation has the same name in
  every document. No `##` is named `General`; no `###` but the events of
  `ui.md`, no table.
- A section, or the document under its title, may start with a description,
  one paragraph without a list or a tag: what the thing is, only when its
  name does not say enough. A rule is never there: it is a statement.
- The rest of a section is clauses: a word alone on its line, `Inputs:`,
  then a list, even for one value. The words of a document are in its
  file, in their order, each at most once per section, then `Statements:`.
- One condition, then its outcome, per line. Several conditions are a
  list under "any of:" or "all of:", whose items carry no tag.
- Lists are numbered when their order matters, else bulleted.
- The clause words and the keywords (`When`, `Otherwise`, `Effect:`,
  `Result:`, `unspecified`, `applies`) are in English; the rest,
  tags included, is in the project's language.
- Every statement of behavior has a tag, unique in its section, or under
  its item when nested. What is bound or declared (a route, a command,
  an input, a field) has none.
  Keep the tag of a statement you reword: tests cite it.
- A local name, `<word>`, stands in backticks, or inside the quotes of a
  displayed text.
- A document too large to read is a folder `_<kind>/`, when the human
  agrees: a file per section, `# <domain>: <section>`, with no `##` but
  the events of `_ui/`;
  `general.md` for the anonymous section; a `README.md`, `# <domain>:
  <kind> index`, listing the files under `Sections:`. Paths do not
  change.

### Definitions

A definition names a computation or a condition used in several places,
or that a reader must check by itself.

```
- [expired] `expired(session: /model/session, t: time): boolean`:
  `t` is 7 days or more after `session.created_at`.
- [rate] `rate(zone: /model/zone): /model/price`:
  - `eu`: 5 €;
  - `world`: 12 €.
```

- A signature longer than its line takes one argument per line.
- The tag is the name, unique among the domain and those it depends on.
- It is total: one value for all its arguments, `optional` when there may
  be none. It reads nothing else: no state, no clock. An entity given in
  argument comes with its fields, as they are where the call is read.
- It is well-defined: what may have no value is read only under the
  condition that gives it one, e.g. a division, the value of a map for a
  key, the first or the greatest item, the data of a variant, the value
  of an `optional`, the fields of an entity.
- It may call itself, on a strictly smaller argument, with a case that does
  not: `depth(folder)` is 0 when `folder.parent` is `none`, otherwise
  1 + `depth(folder.parent)`. An invariant says why this ends, e.g. no folder
  is its own ancestor, without calling the definition.
- A use is a call alone in its backticks, with each argument:
  ``When not `expired(session, now)`.``
- A value left open within limits is not a definition: define whether a
  value fits, and let the effect take any that does.

### Interfaces

For `ui.md`, `api.md` and `outbound.md`. An interface translates between
the outside and the operations, and decides nothing: a condition on the
state, a change of it or a computed input belongs to an operation.

- It gives every input of the operation it runs, also the caller, e.g.
  `session`, and `now`.
- It checks what it receives by type alone, and says what it answers to
  a value not of its type or to a failed fetch: no operation runs then.
- It answers under `Invalid:` the values that no guard of the operation
  accepts, each by a condition on the values of the inputs alone: no
  state, no field of an entity, no input a fetch gives. Together they
  cover every call outside the guards; a refusal that depends on anything
  else is a case of the operation. A page that cannot check a value it sends,
  e.g. the content of a file, leaves it to the `Invalid:` of the `api.md`.
- It answers each case of the operation, tagged with the case's tag;
  cases with the same answer share its line, `- [member], [other]`;
  an `unspecified` case by `Unspecified.`
- What several runs, calls or sends share is written once, in the anonymous
  section, as a default: `Default inputs:`, `Default outcomes:` and
  `Default failure:` in `ui.md`; `Default inputs:`, `Default failure:` and
  `Default answers:` in `api.md`; `Default failure:` and
  `Default delivery:` in `outbound.md`. One that differs gives its own line
  under the clause without `Default`, or its own source for an input, which
  replaces it. What all the domains share goes to that of the root, and is
  not repeated, but for `Default inputs:`: each document gives its own, since
  the source of an input depends on the part.
- It runs a refinement by the path of the operation it refines.
- After no answer, the same call may be made again, and finds the change of
  the first: the case it meets tells the caller something true, e.g. `[held]`
  when they already have the slot, not `[taken]`. The operation has that case.
- Several interfaces of a kind in one domain are one document each, named
  after the kind: `api-public.md` and `api-worker.md`, titled
  `# <domain>: api-worker`.
- With several parts (see [technical.md](technical.md)), each document of an
  interface has `Part:`, its one part, but one of the root that holds only
  defaults. With one, none has. Then:
  - it runs only operations of its part. To use another part, it calls the
    `api.md` of that part, `calls /api/book` in `ui.md`, `Calls /api/book`
    in `outbound.md`, and answers each case of the operation that call runs;
  - it gives the inputs that the call does not give itself. Each side gives
    only what it has: the page the fields, the server its clock and the
    session of the token received;
  - no answer may come, the change having happened or not: `Failure:`,
    in `ui.md` and `outbound.md`, never says that nothing was done, but in
    an outcome of `ui.md` tagged with the `Failure:` of the call in `api.md`,
    or with an `Invalid:` of it;
  - an answer that changes the state of its own part runs an operation of
    that part, by a call by the system of its `api.md`;
  - a message to a part with many instances says which ones, from the state
    of the sender, e.g. "the phones of `booking.user`".
- An operation never cites an interface. One that no interface runs is
  allowed.

### Partial mode

When `Dev43-Specification` is `partial`:

- change existing behavior only where `docs/` specifies it; elsewhere,
  first specify its zone in a `specify-existing` increment;
- `model.md` holds only what the specified zones use;
- only the human sets the mode to `complete`, once no `unspecified` case
  is left.

## Review

In this order, fixing what fails before the next:

1. The script: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py" spec
   --base <base>`, `<base>` being the last commit before the increment.
   Each finding says what is wrong and where; it also checks the patches
   of every feature. The notice [reach] lists the operations nothing
   runs, and the calls no part makes: confirm each is intended.
2. Your own review of the change:
   - [placement] Every statement is in its document.
   - [closed] Every value used is declared; every behavior the change
     asks for has its case.
   - [meaning] Every type, field and variant states its meaning, unless
     its name makes it obvious.
   - [index] No statement gives a non-goal.
   - [description] No description gives a behavior that no statement gives,
     or that one contradicts.
   - [duplicate] Nothing is stated twice or derivable from another line.
   - [examples] Every example illustrates a statement ambiguous without
     it.
   - [tags] Every statement of behavior has a tag.
   - [silver] Every line closes the specification or passes the silver
     rule; delete the lines you are sure do neither.
   - [why] No line gives a reason.
3. [soundness] The `dev43:soundness` check, in a fresh context (see
   `dev43:core`, Agent checks), gate or not, unless the change touches
   only `README.md` or `technical.md`, and neither its parts nor its
   channels. Give it the changed operations the script lists, with
   their dependent domains and refinements.
4. At a gate, the human's review. Hand over the check results and the
   marks, with the statements under `Statements:`. The human reads
   `git diff`, stages each file or hunk once
   read, and rules on the marks. A patch reads as a change of `docs/`
   once opened: `/dev43:open <feature> <n>`, then `git diff -- docs`;
   `/dev43:close` closes it, `/dev43:save` if it was edited. Both unstage
   `docs/`: the human stages `<n>.patch` itself once read. The review is
   done when all changes are staged, new files included.

The human also judges the size of the increment. If it is too large,
return to Exploration, with one of:

- a narrower scope, recorded in the next commit; the rest becomes a
  later increment;
- a feature of `docs_future/`, for a large change: propose a new plan,
  `specify-future` (see `dev43:planning`), and move what is already
  written from `docs/` to the patches of the feature.

## Exit

The exit commit, `[<increment>] Specification`, or the final review in
the last phase (see `dev43:core`, Commits and Final review).
