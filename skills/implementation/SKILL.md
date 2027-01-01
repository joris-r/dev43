---
name: implementation
description: Dev43 Implementation phase of an increment. Use when the plan of the increment reaches the Implementation phase. Writes code until the tests pass, never modifying tests, marking every deviation.
---

# Implementation

Load `dev43:core` first if it is not loaded.

Goal: code that makes the tests pass and follows the specification,
with every deviation marked.

## Exploration

After a return, build on the wip commit; where it disagrees with what
the return committed, the return wins.

1. Read the change, the tests, and the code they touch.
2. Find the fragile areas, the divergences between code and
   specification, and the technical choices the change needs
   (libraries, algorithms, interfaces). A choice the human would care
   about (golden rule) is a change of the `technical.md` of the root (see
   `dev43:core`, Late points); settle the others yourself.

## Amendment

The steps of an Amendment (see `dev43:core`, Amendment):

1. Write the addition in `docs/`, as `dev43:specification`, Writing,
   says, and its new tests, marked as usual. Existing statements and
   tests stay unchanged; otherwise, a return.
2. Run the checks of the Specification phase on the addition (see
   its skill, Review), [soundness] included.
3. Run the new tests: they must fail for the right reason.
4. The human reviews the addition, and an agent check covers the new
   tests (see the Tests skill, Review).
5. Commit only the specification and the new tests as
   `[<increment>] Amendment`, with the state trailers; Next stays
   Implementation.

## Production

Work without interrupting until all tests pass, except disputed ones.

- While working, run the impacted tests, not the whole suite:
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py" impacted --base <base>`
  lists the test files citing a path the increment adds or changes,
  or one using it, where `<base>` is the last commit before the
  increment. Run them with the `Impacted:` command of
  the `technical.md` of the root, or with the test runner when it has none. The
  Full check runs once, before the hand-over.
- Never modify a test written in a Tests phase. If one seems wrong,
  leave it, mark it, explain why in your hand-over, and continue: it
  is a disputed test. Adding the mark, and removing it once the
  reviewer has ruled, are the only allowed edits. In an increment
  without a Tests phase, you may edit a test without changing what it
  checks (e.g. a moved import); mark each such edit. One mark at the
  top of a test file covers all its mechanical renames: an identifier
  of the code renamed the same way at each use.
- Mark the technical choices you are unsure of.
- Add no dependency, service or interface unless the specification
  names it or you mark it. Mark only a real choice: a new capability,
  framework or service, or a library a competent agent might not pick.
  Routine utility libraries of the stack (e.g. serialization, hashing,
  UUIDs) need no mark; list them in one line in your hand-over.
- Never copy specification text into code.
- A doubt on what the specification means, which the tests do not
  settle, is an opening in the specification: an Amendment, or a
  return to Specification.
- In the first increment, also set up the repository (a `.gitignore`
  that keeps out secrets and build output, lock files) and, if any, CI,
  as the `technical.md` of the root says.
- Cite a path in code only where it explains something the reader
  would not otherwise see.

## Disputed tests

The reviewer rules on each disputed test: fix the code, or
correct the test (a return to Tests). A test that faithfully expresses
a wrong decision goes to the human, as a return to Specification. A
return follows `dev43:core`, Returns: the marks of the disputed tests
are removed, as the return is the ruling, and the implementation work
goes into the wip commit.

## Review

In this order, fixing what fails before the next, disputed tests
excepted:

1. The run: the Full check of the `technical.md` of the root passes, except
   disputed tests.
   - [budget] Each suite runs within its `Test budget:` of
     the `technical.md` of the root. A suite over it is made faster, or a
     raise of its budget is proposed to the human, marked.
2. The tests: those written in a Tests phase are unchanged since the
   last Tests commit (`git diff <that commit>` on them shows nothing
   but marks). In an increment without a Tests phase, the diff of the
   tests since `<base>` shows only marked edits that leave what each
   test checks unchanged, a file's mechanical renames under its one
   mark.
3. The agent checks, in a fresh context (see `dev43:core`, Agent
   checks), on the code changed by the increment. Give them also the
   disputed tests with your reasoning, and the routine libraries added.
   - [general] The code implements each statement of the change for
     every state and input of its case, beyond the values of its tests.
   - [added] The code has no behavior that no statement gives, as
     `dev43:core` says (How to read specification, Every document): it is
     removed, or becomes an Amendment.
   - [technical] The code follows the `technical.md` of the root and
     the `technical.md` of its domain. Each `!` rule of
     `Conventions:` whose subject the change touches holds in the whole
     code, not only in the changed part. The operations are atomic, as
     `technical.md` says it is ensured, unless a test level observes it.
   - [protocol-code] The code follows `How:` of each protocol the change
     touches, and reaches its `Goal:` whatever listed break happens,
     but for what an accepted one says.
   - [choices] Every dependency, service or interface the specification
     does not name is marked, or is a routine library of the stack, easy
     to undo.
   - [texts] Each text of `contents.md` the increment writes or changes,
     or that explains a rule it changes, claims nothing on the software or
     the outside that the specification does not say, shows no value beyond
     `showing`, and meets the constraints that can be decided. Its
     languages claim the same. A text the human wrote is reported, never
     changed.
   - [look] For each frame of `_design/` the increment affects: put the
     software in its state, take a screenshot, and compare it with the frame
     and the `Look:` rules. A difference an eye sees is a finding; an exact
     measurement or the sample content is none. Without a means to take
     screenshots in the project, say so in the hand-over.
   - [security] Every entry point, boundary, asset or dependency the
     code adds is covered by `security.md`, and the code has none of
     the common flaws of its stack: injection, secrets in code or logs,
     path traversal, unsafe deserialization, weak cryptography or
     randomness, data shown to an actor who may not see it. While
     `security.md` is empty, only the common flaws. [general] covers
     the mitigations. A flaw is fixed or disputed, as any finding. Mark
     uncovered surface where it is in the code: at the final review,
     the human returns to Specification, or accepts it with a backlog
     entry to update `security.md`.

## Exit

The final review, then the exit commit `[<increment>] Implementation`
(see `dev43:core`, Final review and Commits).
