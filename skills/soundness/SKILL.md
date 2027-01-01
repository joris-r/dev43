---
name: soundness
description: Dev43 soundness check of the specification: finds where it is incoherent, partial or unsound, a document contradicting another, an effect or a result left vague, or an operation that breaks an invariant, as the proof obligations of the B method would show. Run by a sub-agent at the Review of Specification when the change touches the model, the operations, the migrations, the interfaces, the design, the contents, the scenarios, the threat model, the protocols, the performance, the test levels, a tagged rule, a part or a channel of `technical.md`; the human may also call it on the whole of docs/.
---

# Soundness

Load `dev43:core` first if it is not loaded.

Goal: find where the specification is unsound, open or incoherent: a
case of an operation that can break an invariant, as the proof
obligations of the B method would, an effect or a result left
vague, and a document that contradicts another. It is reasoning,
not proof: it reports counterexamples and undecided obligations, never
that the specification is proved.

## Scope

- Called at the Review of Specification, in a fresh context
  (see `dev43:core`, Agent checks): what the change touches, for each
  section of the checks.
  - Operations: the operations the change adds or changes, those
    whose effects touch an invariant it adds or changes, and their
    refinements. `check.py spec` lists the changed operations with
    their dependent domains and refinements.
  - Migrations: the migrations it adds, and the changes of the model
    a released state may break.
  - Interfaces: the pages, runs and calls the change touches, those
    that run the operations above, and the calls to them from another part.
  - Protocols: those the change touches, and those that cite an operation
    or an interface above.
  - Mockups and texts: the mockups and the sections of `contents.md`
    the change touches, and those of the interfaces above.
  - Scenarios: the scenarios the change touches, and those that use
    the operations or the interfaces above.
  - Threat model: the threats and boundaries the change touches, and
    those across which an operation above is reachable.
  - Technical: the kinds of statement the change adds, the levels and the
    `!` statements of `technical.md` it touches.
  - Performance: the sizes and limits the change touches, and the
    sections of `model.md`, the pages and calls it adds.

  For a future version, check `docs/` with the feature applied up to
  each patch the change touches, as
  `check.py render <feature> --to <n>` writes it.
- Called by the human: all of `docs/`, or the part they name.

## Checks

Each section checks one document against those its heading names.

The state after a case is what its `Effect:` states, the rest
unchanged; a case without it changes nothing. Outside all its guards,
an operation has no transition: this breaks no invariant, and the
interfaces that run it answer (see [refused]). An
`unspecified` case has no obligation: it keeps the existing behavior,
unchecked.

### Operations against the model

`operations.md` against `model.md`:

- [initial] The initial state of each instance meets every invariant. A value
  it takes from another instance is given at the start by a channel of
  `Channels:`, which says so, and the state is valid for each value it may
  have, `none` included.
- [one-part] With several parts, an operation reads and changes only the
  state of the instance that runs it: neither its cases nor an invariant
  speaks of another part, nor of every instance. What it needs from another
  is an input, and a guard compares with the state one that must still be
  true. An identifier from another part that names nothing has its case.
- [invariants] Under the invariants and the case's condition, the
  state after a case meets every invariant of its domain.
- [dependents] After the operation and all its refinements together,
  the state also meets the invariants of every domain that depends on
  its domain.
- [references] For each entity a case deletes, take every field that may
  designate it, in its domain and in those that depend on it, unless a
  guard excludes that there is one. The model says what becomes of the
  field, and the state after agrees: the case or a refinement names the
  change, and a field no effect names keeps the identity, which the model
  must allow. A finding is a field on which the model is silent, or a
  state after that it does not allow.
- [determined] A case fixes the state after it and its result, but
  for the choices it leaves open.
- [pure] The rule of a definition names no input but its arguments, nor the
  state. An entity given in argument comes with its fields, and the entities
  these reach, as they are where the call is read.
- [total] A definition has one value for all values of its arguments, those
  that meet the invariants of their types, `none` included when its type is
  `optional`.
- [well-defined] Each part of a definition's rule, an invariant, a guard, an
  effect or a result has a value where it is read: a divisor is not 0, an
  `optional` has a value, an entity exists, a map holds the key, the first of
  a list is of one not empty. It may owe it to the condition it is read under;
  in a definition, to the types of its arguments; in an operation, to the
  types of its inputs, to the invariants, to no case above applying, to the
  conditions above it in its `all of:` holding, or in its `any of:` not, and,
  in an effect or a result, to the guard.
  The same for a migration, with the invariants of its earlier form, and
  for each value and condition of `ui.md`, `api.md` and `outbound.md`: an
  answer or a send reads the state after its operation, where a deleted
  entity has no field, and a hidden element needs no value.
- [well-founded] Each call of a definition to itself, directly or through
  others, is on a strictly smaller argument, for an order in which one cannot
  go down forever, e.g. from a folder to its parent, when an invariant says
  that none is its own ancestor. Nothing rests on itself:
  - an invariant that one of these four obligations relies on does not call
    the definition;
  - an invariant of a type calls no definition that takes or returns a value
    of that type, directly or through another. That of an entity or of a
    state may.
- [feasible] In every state where a case applies, some state after and
  some result meet its effect and its result, whatever the words that
  leave a choice.
- [parallel] The effects of a case, the operations it runs included,
  change different data; each operation it runs keeps the invariants
  alone, and one of its cases applies whenever the case does.
- [refinement] After `applies, and:`, a refinement only changes the
  state of its own domain, or narrows a choice the case leaves open:
  what it says of the rest is allowed by the case, and some value
  remains, for all the refinements of the operation together.
- [state] Every value an operation reads or changes is declared in
  the model, every value it changes is of its domain, and every field
  gets its value from the initial state or an operation.

### Migrations against the model

`migrations.md` against `model.md` and the earlier form, the model
changed by its `Earlier:`:

- [migration] A migration the change adds takes every state meeting
  the invariants of its earlier form to a state meeting the
  invariants of its domain and of every domain that depends on it. A
  change of the state, a type or an invariant within it, that a
  released state may break has its migration.
  Data outside all its guards already meets the model.
- [migration-order] Two migrations that `After:` leaves unordered: neither
  reads or changes what the other changes.
- [migration-determined] A case fixes the state after it, but for
  the choices it leaves open.
- [migration-feasible] In every state where a case applies, some state
  after meets its effect.
- [migration-state] Every value a migration reads is declared in the
  model or in its `Earlier:`, and every value it changes is of its
  domain.

### Interfaces against the operations

`ui.md`, `api.md` and `outbound.md` against `operations.md`,
`model.md` and `technical.md`:

- [display] Every outcome of an operation the UI calls or runs has a display;
  every value shown says where it comes from; of the elements and the
  state, the UI changes only what is on display. A value of the state comes
  from the result of an operation, run by the section or by the one that gives it the value: a
  finding is a value no operation reads.
- [plain] A trigger, an effect or a value in plain words, in place of a usual
  wording, is precise enough to test, says nothing a usual wording already
  says, e.g. `click on save` for `click on ./save`, and hides no call, no
  run, no change of the state nor condition on it. Being in plain words is no
  finding.
- [outcomes] What `Failure:` of `ui.md` shows, its own or the default, never says
  that nothing was done: the operation may have run; only an outcome tagged
  with the `Failure:` of the call in `api.md`, or with an `Invalid:` there, may.
  A run with a fetch among its sources has one. One tagged `!` has a channel that says the answer comes
  with the page or with another answer, and this holds for every trigger of
  its event. Every element a default names is in the section of
  each call it answers. A call or a run has an outcome under `Invalid:` for
  each input whose source can hold a value outside its type, unless the page
  cannot check it, e.g. the content of a file: then the `api.md` refuses it,
  and the `Failure:` of `ui.md` answers.
- [refused] For each call and run of `ui.md` and each call of `api.md`, every call
  outside all the guards of the operation meets a condition under
  its own `Invalid:`, or, for a value the page cannot check, under the one of
  the `api.md` it calls, and none that a guard accepts does. The condition reads
  only the values of the inputs: no state, no field of an entity, no
  input a fetch gives. A refusal that depends on these lacks its case.
- [double-call] A control whose call changes the state, as the
  `Effect:` of its operation says, is `disabled while a call of` its
  event `waits`, unless a second call leaves the state as one does:
  nothing waits for an answer, and a second action sends a second call.
- [again] After no answer, the same call made again finds the change of the
  first: the case it meets tells the caller something true, e.g. `[held]`,
  not `[taken]`.
- [refresh] A section stays right after each call the same instance may make
  while it is on display, itself, in a dialog or in a component, when its
  operation changes what it shows: the outcome changes the elements, or a
  follow-up refreshes them, never `close of` a dialog, which may close
  before the answer. A trigger by call lists every case that changes
  what is shown.
- [loop] No chain of follow-ups comes back to its first event without an
  action of the person.
- [parts] The caller has what it gives: each source of a call is data of its
  own part, e.g. a page has neither the session nor the clock of the server.
  Each call goes over a channel of `Channels:`, and each call that something
  can make to a part is in an `api.md` of that part. A message to a part with
  many instances says which ones, from the state of the sender. When the
  server renders the pages, nothing follows an outcome of a page loaded
  before.
- [answers] Every value an answer of `api.md` gives is of the result
  of its case or of the state after it, or is an input. The answer to a call
  from another part tells apart the cases whose outcomes differ there. Once the
  conditions of `Invalid:` of the anonymous section are checked, every
  input no fetch gives has a value of its type.
- [repeated] When a send of `outbound.md` may arrive twice, retried after
  no answer or sent again after a stop, and one of its answers triggers a
  call of `api.md`, a second call with the same values meets a case meant
  for it, or leaves the state as one does.
- [outbound] A send of `outbound.md` reads only the inputs and the
  result of its case and the state after it, no field of a deleted
  entity; `For each:` holds no rule; an answer matches at most one item of
  `Answers:`. An operation run by an effect has no send of its own: when
  one follows its case, it also follows the case that runs it, or that is
  a mark. The answers of a fetch yield a value of the type of the input it
  is the source of; an answer that changes the state is the trigger of a
  call of `api.md`.

### Protocols against the operations and the interfaces

`protocols.md`, when there is one, against all:

- [protocol-agreement] The operations, the events and the calls it cites do
  what it says of them.
- [protocol-goal] The steps reach the goal, whatever the order and the losses
  `Channels:` allows, and whatever listed break happens, but for what an
  accepted one says. A finding is a run
  that misses it: the steps, in order, with the state of each part.

### Mockups and texts against the interfaces

`design.md` and `contents.md` against `ui.md`, `api.md` and
`outbound.md`:

- [design] A mockup shows every element of its `ui.md` section, in each
  look it can take, and nothing the section lacks; each frame is a state
  that can occur. A combination of looks without a frame is no finding. The
  looks of a component with its own mockup are shown there, once. No look rule
  says what a frame shows.
- [text-cited] Every text an interface shows or sends, beyond what it
  states exactly, cites a section of `contents.md`.
- [text-truth] No goal or constraint there needs a claim that no statement
  makes.
- [text-values] No goal or constraint there names a value of the state: the
  interface gives it after `showing`.

### Scenarios against the interfaces and the operations

`scenarios.md` against `ui.md`, `api.md`, `operations.md` and
`security.md`:

- [scenario-start] Operations can reach the state of `Start:` from the
  initial state, each open page can show it, and nothing it leaves out
  changes a step. What depends on
  an order is in `Steps:`.
- [scenario-walk] Walk each scenario from its start, each step over once
  all it causes is done, and time moving only as much as a step says: each
  action is a trigger of `ui.md` or a call of `api.md`, available at
  that step, or for an attacker a request across a boundary of
  `security.md`, and each thing got back is what the operations and
  the interfaces give. A thing shown that no statement gives is a
  missing statement.
- [scenario-attack] In an abuse scenario, the attacker is an actor of each
  threat it plays, at the boundary of that threat, and what stops the
  attack is a statement its `Mitigated:` cites.

### Threat model against the operations

`security.md` against `operations.md` and the interfaces:

- [threats] Every threat of `security.md` comes through the boundary
  of its section, and its ruling holds: the words after `Mitigated:` say
  what its paths state; these paths are enough to stop it wholly, or
  `Accepted:` states all that remains.
  A ruling that refers to another threat's ruling holds as that one
  states it.
- [threat-coverage] `Exposes:` pairs each asset an operation reachable
  across the boundary reads or changes with the actors who reach it, and
  a threat of that boundary covers each pair, unless `Trust:` does. At
  Review, check the pairs the change adds or alters: a new
  actor, asset or reachable operation, or a changed effect of one. A
  finding is a pair without a threat, or a concrete attack: the requests
  an actor makes, and what they get beyond the operations and
  `Accepted:`. "It could be safer" is none, nor is an attack that
  needs a flaw of a dependency, the platform or the cryptography, or a
  negligible chance.
- [threat-minimal] No threat can be removed, or merged into another, with
  every pair still covered and no ruling lost; two threats on a pair are
  two only if the human could rule otherwise on one, or a scenario plays
  one. No path of a mitigation can be removed with the mitigation still
  holding. The finding is the merge or the removal.
- [access] Every operation reachable across a boundary states who may
  run it, in its cases. When a threat cites the case of several
  operations, no operation reaching its asset is missing: neither the
  guard, nor its case in the list.

### Technical against the other documents

`technical.md` against all:

- [observable] Each statement without `!` is observed by at least one level
  of `Test levels:`.
- [decidable] Each `!` rule under `Conventions:` can be answered by yes or
  no from the repository; each `!` fact under `Stack:` names who provides
  it, and nothing in the repository could show it.

### Performance against the model and the interfaces

With a `performance.md`, against `model.md`, `ui.md`, `api.md` and
`technical.md`:

- [performance-limits] Every section of `model.md` whose values the
  state holds with no maximum number, and every input that can be
  large, has its size; every page of `ui.md` and every call of `api.md`
  is under exactly one limit; `technical.md` has a level observing the
  response times, on data seeded to the sizes, under `Load:` if any.
- [performance-sizes] A state with all the sizes at once meets the
  invariants.

## Report

- A counterexample: the case path, the invariant path, and a state
  meeting the invariants and the condition that the case leads out
  of them. For any other finding: the two paths that disagree, or
  the path and what it lacks.
- An undecided obligation: the case, the invariant, and what leaves it
  open, e.g. a vague effect or an unstated meaning.
- Otherwise: "no counterexample found", with the obligations checked.

Each finding is a decision for the human: a missing condition, a
changed effect, a wrong invariant, or which document is right. At
Review, the specifier marks each one where it applies for the
human. On a call by the human, report them; a fix is an increment.
