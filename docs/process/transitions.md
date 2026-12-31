# The moves

A move changes the [state](state.md) of the process, which changes in no
other way. Between two moves, the human and the agents work: they discuss, write, or
check.

Taken as given, besides the state: the roles of
[the process](README.md#roles).
The **base** of an increment is the last commit before it, so its whole
change is the diff since the base.

A move is atomic: its guard holds, its input comes, then all its effects and
outputs happen at once. When the process has to wait in the middle, there are
two moves, and the first one changes what is
[awaited](state.md#waiting). Each move has these clauses, an empty one left
out:

- `Guard:` the states where the move is possible.
- `Input:` what triggers it, and from whom. Without it, the move happens as
  soon as its guard holds.
- `Effect:` every change of the state, commits included. What it does not
  name stays as it was.
- `Output:` what is shown to the human.

## What the moves rely on

### What holds for every move

- Only the word `next` of the human passes a gate or approves a plan. Any
  other answer is discussion, and the state stays the same.
- Under supervision, the orchestrator gives the inputs of the human and
  receives the outputs, with [three limits](#supervised-runs).
- Every commit writes the state in its trailers, and its decisions in its
  body: what was decided and why. None is made while a patch is open.
- History only grows: a commit is never amended, squashed or rebased. What
  is undone is reverted, what is wrong is redone in a new commit. So the
  reasons of what was abandoned stay, and one sees where the gates fell short.
- While the human reviews, the index is theirs: they stage what they have
  read, and the agent leaves it as it is. Elsewhere, the agent stages
  freely.
- The human pushes.
- Each message of the agent starts with where the process is once the
  message is done: `[<Phase> · <Step>]`, `[Planning]`, `[Pause]`, or
  `[Supervise · <feature>]`.
- Every move keeps [what always holds](state.md#what-always-holds).

### What enforces the moves

- **git** keeps the recorded state: a fresh session reads it in the trailers,
  and the reverts and the `(wip)` commits keep the work.
- **The script**, `check.py`, refuses to open, save or integrate a patch when
  the guard does not hold. It reports a patch still open before a commit, a
  specification that is not well-formed, a patch that no longer applies, and
  a tag without a test.
- **The skills** hold all the rest: they are instructions the agent follows,
  and nothing else stops it.

### Typical plans

Each is a starting point, by its goal:

- **full**: change the behavior.
  - Specification, Tests, Implementation.
  - The first increment of a new project is one: it sets the stack and the
    conventions through a trivial feature.
- **technical**: a technical change that needs a decision of the human, same
  behavior.
  - Specification, Implementation.
- **clarify**: make a specified behavior clearer.
  - Specification, Tests.
- **specify-existing**: specify a behavior the software already has.
  - Specification, Tests.
- **specify-future**: write a feature ahead.
  - Specification.
- **fix**: correct a bug, the specification being right.
  - Tests, Implementation.
- **formal**: change the form of the specification, same behavior, same
  paths.
  - Specification.
- **tests-only**: change the tests or their tooling, same behavior.
  - Tests.
- **code-only**: change the code, the tooling or the configuration, same
  behavior, without a decision the human cares about.
  - Implementation.
- **migrate**: bring the project to the current form of Dev43.
  - Specification, Tests, then Implementation if a behavior changes.

### Choosing the gates

The gates follow the harm the change can do, not its size. Besides the
final review, always there:

- no specified behavior changes: none;
- the behavior changes, and the human already reviewed it in a feature:
  none;
- the behavior changes, and the increment writes it: the Review of
  Specification;
- later work builds on the change, and redoing it would cost much, e.g. the
  model or the stack: the Review of Specification;
- the change holds a decision the human may not share, e.g. a new concept,
  a choice hard to reverse, a new asset or entry point: the Exploration of
  Specification;
- the first increment of a project: all of them, as everything is new: the
  human discovers the process, and can review every choice.

The human adds or removes a gate at any time.

## Starting

### Set up Dev43

Guard:
- The project has no recorded state.

Input:
- From the human: `/dev43:init`, the name of the software, and the folders of
  the specification and of the future.

Effect:
- The position is Pause.
- The coverage is complete without existing source code, partial with it. No
  other move makes it partial.
- Commit `[init] Dev43 setup`: `CLAUDE.md`, the two folders and their first
  files.

Output:
- What was created.

### Start a session

Guard:
- The agent has a fresh context, e.g. after a `/clear`.

Effect:
- With uncommitted work, the step is awaited: only the mind of the human
  still holds it.
- Otherwise, a `next` to go on is awaited.

Output:
- Where the project stands, in one line, and the uncommitted files.

### Go on

Guard:
- The step, or a `next` to go on, is awaited.

Input:
- From the human: the step, or `next`.

Effect:
- Nothing is awaited. The position is, for the first that applies:
  - the step the human gave;
  - the phase in progress, at its Exploration;
  - Planning of the next increment, in a supervised run or in Pause.

## Planning

### Start Planning

Guard:
- The position is Pause.

Input:
- From the human: the work they want, or `next`.

Effect:
- The position is Planning.

Output:
- On a `next` alone: the open features, each with its next increment, and the
  project backlog, to choose from.

### Propose a plan

Guard:
- The position is Planning, or the plan no longer fits, e.g. a point it
  missed, or a scope that grows.

Input:
- From the agent: a plan.

Effect:
- The approval of the plan is awaited.

Output:
- The slug, the scope, the phases and the gates, with the reason of each gate.
- During an increment, the step where the work goes on: the Exploration of the
  phase in progress, or the same step when the work done still fits.

An increment carries one coherent subject; the others go to the backlog. A
change too large for one increment is first [written ahead](#features). The
first increment of a project frames it: its purpose, its stack and its
conventions, through a trivial feature that runs through the whole stack; on
existing code, it describes the stack and the conventions as they are.

### Approve the plan

Guard:
- The approval of the plan is awaited.

Input:
- From the human: `next`.

Effect:
- The plan is the one proposed; the next commit records it. The phases
  already committed stay as they are.
- From Planning, the position is the Exploration of its first phase.
- During an increment, the position is the step that the plan proposed names.

## In a phase

Specification runs in the session with the human or, under supervision, in a
sub-agent. Tests and Implementation each run in a sub-agent, the tester and the
implementer, in a fresh context, from what is committed alone; the agent of the
session relays its exchanges with the human word for word. So the tests come
from the specification alone, and what was said but never written shows up as a
gap.

### Reach a gate

Guard:
- The step is a gate of the plan, and not the final review.
- In Exploration, no point is open. In Review, the checks pass, no finding is
  open, and the marks left are for the human.

Effect:
- The `next` of the gate is awaited.

Output:
- In Review: the change to read, the results of the checks, and each mark with
  its place and its reason.
- What `next` will do.

### End Exploration

Guard:
- The step is Exploration, with no point open.

Input:
- At a gate, from the human: `next`.

Effect:
- The step is Production.

### End Production

Guard:
- The step is Production: the artifact is written, each doubtful choice has a
  mark, and the checks of the phase pass.

Effect:
- The step is Review.

### Report the findings of an agent check

Guard:
- The step is Review, and part of the artifact is not yet checked: all of it
  at first, then only the fixes.

Input:
- From the reviewer, an agent in a fresh context: its
  findings, and its rulings on the marks of the tests and of the code. It is
  given the change, the statements to check against, the results of the
  checks and the marks, without the reasoning of the one who wrote it.

Effect:
- Each finding is open.
- Each mark ruled on is removed: its choice is accepted, or its content
  changed.
- After three checks that still report findings, a ruling of the human on
  them is awaited.

### Answer a finding

Guard:
- A finding is open.

Input:
- From the one who wrote the artifact: a fix, or the reason to dispute it.

Effect:
- The finding is fixed, and the artifact changed; or it is disputed, and a
  ruling of the human is awaited.

### Rule on a point

Guard:
- A mark, a disputed finding or a retrospective point is open, and the
  process waits for the human.

Input:
- From the human: the ruling.

Effect:
- The ruling is recorded, and the point is no longer open.
- A mark is removed: its choice is accepted, or its content changed.
- A disputed finding is dropped, or fixed.

### End a phase

Guard:
- The step is the Review of a phase other than the last.
- The checks pass, no finding is open, and the only marks left are late
  points for the next gate of the human.

Input:
- At a gate, from the human: `next`.

Effect:
- The position is the Exploration of the next phase of the plan.
- Commit `[<increment>] <Phase>`, or `[<increment>] <Phase> (return)` when the
  phase is done again: the artifact, the decisions, the open marks with their
  reasons, the retrospective points.

### Stop for the human

Guard:
- Any step, gate or not, meets a point that needs the human:
  - a choice that matters to them and that the agent cannot settle;
  - a mark on the specification, in its phase;
  - the addition of an [amendment](#amend);
  - a change of a decision they approved.

Effect:
- Their answer is awaited.

Output:
- The point, and that the plan missed it.

The plan sets the least attention asked of the human, never the most.

### Answer a stop

Guard:
- An answer to a stop is awaited.

Input:
- From the human: the answer.

Effect:
- Nothing is awaited, and the step goes on; or the answer triggers another
  move, e.g. a [return](#return).

## Going back

### Add a late point

A late point is one missing from the specification, found after its phase.
One the human would not care about is settled in the tests or the code,
without a move. The others go by their size: a small one is added here, or by
an [amendment](#amend) when Implementation finds that it needs a test; a
larger one, or a change of what was agreed, is a stop, then a
[return](#return).

Guard:
- The phase is Tests or Implementation.
- The addition is small. It needs no new test; or, in Tests, one or two, which
  join the work of the phase.

Input:
- From the tester or the implementer: the addition.

Effect:
- The specification has the addition, with a mark for the next gate of the
  human.
- In Tests, when it needs a test, the Review of Tests becomes a gate: the
  human rules on the addition before code is built on it.

### Amend

Guard:
- The step is the Production of Implementation.
- A small missing statement is written, with its one or two tests, checked by
  an agent. No existing statement or test changes.

Input:
- From the human: the approval of the addition.

Effect:
- The plan has a small Specification and its Tests inserted, both done.
- Commit `[<increment>] Amendment`: the addition and its tests alone. The code
  in progress stays uncommitted.

### Return

Guard:
- A step shows that an earlier phase was wrong, the final review included.

Input:
- From the human; or, for a return to Tests, from an agent check, e.g. on a
  disputed test.

Effect:
- The plan has that phase appended, then the later phases that build on what
  it changes, with the same gates.
- The position is the Exploration of that phase.
- With uncommitted work, commit `[<increment>] <Phase> (wip)`: this work, its
  marks included. When its phase comes again, it raises the marks that still
  apply.

The body of the first `(return)` commit says why the return happened.

## Ending

### Hand over the increment

Guard:
- The step is the last Review of the plan.
- The checks pass, and no finding is open.

Effect:
- The final review is awaited. It takes the place of the gate of this Review.

Output:
- The changes of the specification the human has not yet reviewed.
- What changed for a user, and how to try it.
- The retrospective points, on the project, the feature and the process, with
  a few leads to go further.

### Approve the increment

Guard:
- The final review is awaited, and each point and each mark is ruled on.

Input:
- From the human: `next`.

Effect:
- The backlog, the lessons of the feature and the project files hold what the
  human approved.
- The entry the increment did leaves the backlog.
- The position is Pause.
- In the last increment of a supervised run, the supervision ends.
- Commit `[<increment>] <Phase>`, the exit commit of the last phase.

Output:
- For each approved change of the plugin, an issue to send.

A rejection is a [return](#return).

### Ask to abandon

Guard:
- An increment is in progress.

Input:
- From the human: the wish to abandon it.

Effect:
- The choice of what to keep is awaited.

Output:
- The entries of the backlogs that the increment added or changed.

### Abandon

Guard:
- The choice of what to keep is awaited.

Input:
- From the human: the entries to keep, and what becomes of the entry the
  increment came from: written again as the need it served, or removed.

Effect:
- The artifacts are back as they were at the base: the uncommitted work is
  discarded, the commits of the increment reverted together.
- The backlogs hold what the human chose.
- The position is Pause.
- Commit `[<increment>] Abandon`: why, and what would have avoided it.

## The backlog

### Edit the backlog

Guard:
- The position is Pause. Nothing else of the project changes there.

Input:
- From the human: an entry, or their approval of a proposed one.

Effect:
- The project backlog is changed.
- Commit `[backlog] <summary>`.

## Supervised runs

A supervised run carries out the outline of a feature, one increment after
another. The orchestrator stands for the human in every move, with three
limits:

- to change a decision the human approved, it stops and waits for them;
- only the human abandons an increment, or stops the run;
- only the human trusts an actor with an asset: until then, the orchestrator
  rules on a threat for the pair, and suggests the trust among the points for
  the human.

It stops only for the first: the human is not focused on a long run, and an
approval given in passing protects nothing.

Each of its rulings that the human would care about goes, in one line, under
`## For the human` of the feature, in the last commit of the increment.

### Propose a run

Guard:
- The position is Pause.
- The human approved the feature, it settles every decision that matters to
  them, and the script has no finding on it.

Input:
- From the human: the feature to carry out.

Effect:
- The approval of the run is awaited.

Output:
- The increments of the outline to run.

### Start the run

Guard:
- The approval of the run is awaited.

Input:
- From the human: `next`.

Effect:
- The supervision and the feature are set, until the run ends, between
  increments too. The first commit records them.
- The position is Planning of the first increment not done.

### Hand over the run

Guard:
- The last increment of the outline is committed.

Effect:
- The review of the run is awaited.

Output:
- What the feature changed for a user, and its scenarios to try.
- The threats it added, and how each was ruled.
- The points kept for the human.

### Approve the run

Guard:
- The review of the run is awaited, and each point is ruled on.

Input:
- From the human: their approval.

Effect:
- The backlog holds the points the human kept: what they want otherwise is a
  new increment.
- Nothing is awaited.
- Commit `[backlog] <summary>`.

### Stop the run

Guard:
- A run is in progress.

Input:
- From the human: the wish to stop it.

Effect:
- The supervision ends; the next commit records it.
- An increment under way goes on with the human, and keeps its feature until
  it ends.

## Features

A feature is a large change of the specification
[written ahead](state.md#docs_future). An increment of the plan
specify-future writes, corrects or removes one subject of it, and leaves the
specification, the tests and the code as they are. An increment inserted in
the outline renumbers the later ones, their patches with them. To abandon a
feature is an increment of the same plan, which deletes its folder.

### Open a patch

Guard:
- No patch is open, and no change of the specification is staged.

Input:
- From the human, or the specifier in a specify-future increment:
  `/dev43:open <feature> [<n>]`.

Effect:
- The patch `n` is open, an empty one if it is new. By default, the first.
- The specification shows the feature up to `n`, the earlier patches staged,
  so that the diff shows `n` alone.

### Save the patch

Guard:
- A patch is open, with no conflict left in the specification.

Input:
- From the human or the specifier: `/dev43:save`.

Effect:
- The patch holds the edits, and the later ones are adapted to it.
- No patch is open. The specification is as it was before, unstaged.

Output:
- The first later patch that no longer applies, if any: to be opened and
  corrected.

### Close the patch

Guard:
- A patch is open.

Input:
- From the human or the specifier: `/dev43:close`.

Effect:
- No patch is open, and the edits are discarded. The specification is as it
  was before, unstaged.

Output:
- The command that recovers the edits, if any.

### Integrate the patch of an increment

Guard:
- The step is the Production of the first phase of an increment that carries
  out an outline.

Effect:
- The patch of the increment, if it has one, is applied to the specification
  and deleted.
- The outline shows the increment as done.
- For the last one, the folder of the feature is deleted: its open lessons and
  the points for the human go to the project backlog.

A change of the specification outside a feature corrects the patches it
breaks, in the same increment.

## Version and coverage

### Update the version

Guard:
- The project follows an earlier version of Dev43 than the plugin's.
- The project is in the current form: a [migration](#typical-plans) made it
  so, or the new version changes nothing in it.

Input:
- Without a migration, from the human: their approval.

Effect:
- The version is the plugin's. The last commit of the migration records it,
  or else the next commit.

A migration starts in Pause, before any other increment when the major or
minor version differs. It is one increment, or a feature with one patch per
subject, then its landing. Its Tests may take one commit per domain.

### Complete the coverage

Guard:
- The coverage is partial, and no case is left `unspecified`.

Input:
- From the human: their word that it is complete.

Effect:
- The coverage is complete; the next commit records it. No move goes back.

The coverage grows by increments that specify existing behavior, one zone at
a time: the human states what the zone should do, and the agent confronts it
with the code.
