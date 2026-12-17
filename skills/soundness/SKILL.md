---
name: soundness
description: Dev43 soundness check of the specification, after the proof obligations of the B method. Run by a sub-agent at the Verification of Specification when the change touches the model, the operations, the UI, the design, the contents, the scenarios or the threat model; the human may also call it on the whole of docs/. Checks that every operation keeps the invariants, that every extension keeps the operation it extends, that every threat is ruled and none is missing, and that the documents agree.
---

# Soundness

Load `dev43:core` first if it is not loaded.

Goal: find where the specification is unsound, open or incoherent: a
case of an operation that can break an invariant, as the proof
obligations of the B method would, a state or an input no case
settles, and a document that contradicts another. It is reasoning,
not proof: it reports counterexamples and undecided obligations, never
that the specification is proved.

## Scope

- Called at the Verification of Specification, in a fresh context
  (see `dev43:core`, Agent checks): the operations the change adds or
  changes, the operations whose effects touch an invariant it adds or
  changes, their extensions, the UI elements, mockups and scenarios
  that the change touches or that use those operations, and the
  threats and boundaries the change touches.
  `check.py spec` lists the changed operations with their dependent
  domains and extensions. For a future version, check `docs/` with the
  feature applied up to each patch the change touches, as
  `check.py render <feature> --to <n>` writes it.
- Called by the human: all of `docs/`, or the part they name.

## Obligations

The state after a case is what the case states, with the `Then:`
statements that follow it, the rest unchanged.

In scope:

- [initial] The `Initial state:` meets every invariant.
- [partition] In every state meeting the invariants, each input of
  its type meets at most one case of a bulleted list, and at least one
  case of either list unless `Then:` has a statement after no refusal.
  A case stated as `unspecified` counts here and carries no other
  obligation.
- [invariants] Under the invariants and the case's condition, the
  state after a case meets every invariant of its domain.
- [dependents] It also meets the invariants of every domain that
  depends on its domain.
- [determined] A case fixes the state after it and its result, but
  for the values it leaves free.
- [extension] An extension keeps or weakens the precondition of the
  operation it extends, keeps or strengthens its effects, and the two
  together keep the invariants.
- [migration] For a future version that adds or strengthens an
  invariant: its migration takes every state meeting the invariants
  of `docs/` to a state meeting the new ones.

## Coherence

- [state] Every value an operation reads or changes is declared in
  the model, every value it changes is of its domain, and every field
  gets its value from the initial state or an operation.
- [display] Every outcome of an operation the UI runs has a display;
  every input of a trigger has a source; every value shown is a
  field, a definition or a result; the UI changes only what is on
  display.
- [design] The mockup of a `ui.md` section, its `Mockup:`, shows
  every part and state of the section, and nothing the section
  lacks; the states of a component with its own mockup are shown
  there, once.
- [contents] Every section of `contents.md` is cited by a `ui.md`
  element or by the case of an operation that sends it, and every
  element or case that carries authored text cites one.
- [scenarios] Walk each scenario from its starting state: each action
  is a trigger of `ui.md`, available at that step, or for an attacker
  a request across a boundary of `security.md`, and each thing seen is
  what the operations and the UI give.
- [threats] Every threat of `security.md` is in the `Threats:` of
  the boundary it crosses, and is ruled: the words after
  `Mitigated:` say what its paths state, each path a statement that
  mitigates it, and `Accepted:` states what remains.
- [coverage] For each actor of a boundary and each asset an
  operation reachable across it reads or changes for that actor: a
  threat of that boundary covers the pair. At Verification, check
  the pairs the change adds or alters: a new actor, asset or
  reachable operation, or a changed effect of one. A missing threat
  is a finding: the threat to propose.
- [access] Every operation reachable across a boundary states who may
  run it, in its cases, by a rule of `All operations:`, or by a
  shared rule it applies.
- [applies] A case applying a shared rule carries the rule's tag;
  an operation the rule fits applies it, or its own cases state the
  difference.

## Report

- A counterexample: the case path, the invariant path, and a state
  meeting the invariants and the condition that the case leads out
  of them. For a coherence finding: the two paths that disagree, or
  the path and what it lacks.
- An undecided obligation: the case, the invariant, and what leaves it
  open, e.g. a vague effect or an unstated meaning.
- Otherwise: "no counterexample found", with the obligations checked.

Each finding is a decision for the human: a missing condition, a
changed effect, a wrong invariant, or which document is right. At
Verification, the author marks each one where it applies for the
human. On a call by the human, report them; a fix is an increment.
