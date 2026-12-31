# The state

The state of the process, as data: first each piece, with its meaning
and its values, then where each is kept. The moves that change it are in
[transitions.md](transitions.md).

Taken as given, besides those of [the process](README.md): a commit, a
file, the context of an agent (lost on a `/clear`).

## The pieces

### Position

Where the process is.

- **Increment**: the one in progress, by its slug, or none.
- **Phase**: Planning, or one element of the plan's sequence of phases
  (e.g. its second Specification); Pause when there is no increment.
- **Step**: Exploration, Production or Review; none in Planning and in
  Pause.

### Waiting

What the process expects from the human, or nothing: a `next`, at a gate or
to go on; the approval of a plan or of a run; an answer; a ruling; the step;
the choice of what to keep; the final review; the review of a run. While
something is awaited, only its answer, or another input of the human, makes
the process move.

### Plan

The plan of the increment.

- **Scope**: the change, in one sentence.
- **Phases**: the sequence of phases it goes through, at least one.
  Planning makes it forward, in the order Specification, Tests,
  Implementation; a later change may append or insert phases, so that a
  phase may come again.
- **Gates**: the steps that end in a stop, where the human's `next` is
  awaited, each an Exploration or a Review of a phase of the sequence.
  The last Review is always one: the final review.
- **Feature**: the future feature whose outline it carries out, or
  none.
- **Supervised**: whether an orchestrator decides in place of the
  human.

Planning decides it, starting from a
[typical plan](transitions.md#typical-plans). Any later step may
challenge it; when it no longer fits, it changes, and the new plan holds
from then on. Two changes are not forward:

- a **return** appends the earlier phase that a later step shows was
  wrong, then the later phases that build on it, e.g. Specification,
  Tests, Implementation becomes Specification, Tests, Implementation,
  Specification, Tests, Implementation;
- an **amendment** inserts, within Implementation, a small Specification
  and its Tests, then Implementation goes on.

An abandon does not change the plan: it ends the increment and undoes
its work: the artifacts are back as they were before it. The human may
keep only what Pause may change, the entries of the backlogs; then the
process is in Pause.

### Artifacts

The specification, the tests and the code, each as last committed and as
being changed by the current step.

The specification is in `docs/`, and its future versions in
`docs_future/`; `.dev43.toml`, at the project root, may declare other
folders.

### Reading

The parts of the change of the specification that the human has read:
it organises their reading, and is not the validation, which is done
only when the human says so.

### Marks

Each choice in doubt, on an artifact. A mark is open until
the reviewer rules on it: accepted, or rejected and the content changed.

### Feedback

What a step or a phase hands to the next ones.

- **Findings**: those of the agent checks, each open until it is fixed or,
  when the one who wrote the artifact disputes it, until the human rules on it.
- **Rulings**: the human's, on marks and disputed findings.
- **Retrospective points**: on the project, the feature or the process,
  gathered along the increment and ruled on at the final review.
- **Lessons**: what an increment of a feature taught that a later one
  needs, each naming the increments it serves.
- **For the human**: under supervision, what the human reviews at the
  end: the orchestrator's rulings and the retrospective points.

### Decisions

Each decision made: what was decided, why, and the alternative set
aside when it was a real contender. A decision the human approved holds
until the human reopens it.

### Future

- **Backlog**: the candidate increments of the project.
- **Features**: the large changes written ahead, each with its
  description, its outline (its increments, in order, each done or
  not), its lessons, its items for the human, and the patch of the
  specification of each increment that changes it.
- **Open patch**: the feature and the increment whose patch is applied
  to the specification for editing, or none.

### Context

- **Version**: the version of Dev43 the project follows.
- **Coverage**: whether the specification is complete or partial.

## What always holds

- In Pause, there is no increment, no plan, and no open mark; between two
  increments of a supervised run, only the feature and the supervision stay.
- At a commit, no patch is open.
- An open mark at a commit is a late point waiting for the human's next
  gate, or belongs to a `(wip)` commit, whose phase will raise it again.
- At the exit commit of a phase, no finding is open.
- A supervised increment carries out a feature.
- A done increment of an outline has no patch.

## Where it is kept

By place, each with the pieces it holds.

### The trailers of the last commit

Those of the last commit that has them, each with what it holds:

- `Dev43-Increment`, `Dev43-Next`: the increment, and the phase in
  progress, which is the `Dev43-Next` of that commit.
- `Dev43-Scope`, `Dev43-Phases`, `Dev43-Gates`, `Dev43-Feature`,
  `Dev43-Supervised`: the plan; `Dev43-Gates` leaves out the final
  review. The skills also record `Dev43-Shape`, the name of the typical
  plan.
- `Dev43`, `Dev43-Specification`: the version and the coverage.

Every commit writes the trailers again, copying the unchanged values. In
Pause, only `Dev43`, `Dev43-Specification` and `Dev43-Next` are
written, and `Dev43-Feature` and `Dev43-Supervised` between two
increments of a supervised run.

### The context of the agent, and the mind of the human

- The step, and what is awaited.
- The increment and its plan, until its first commit: Planning has none.
- The feedback of the current step, until a commit.

### The files and git

- The artifacts: the commits, and the working tree for the work in
  progress; a `(wip)` commit when a return leaves a phase unfinished.
- The reading: the git index, where the human stages each file or hunk
  once read.
- The marks: the comment `@dev43:unsure` in the files; each still open
  at a commit, also in its body.
- The decisions, and the feedback past its step: the commit bodies.

### `docs_future/`

```
docs_future/
  BACKLOG.md            the project backlog
  <feature>/
    BACKLOG.md          description, ## Outline, ## Lessons, ## For the human
    <n>.patch           the change of docs/ by the increment n
```

- The project backlog: one short line per candidate increment, that the human
  reads in seconds.
- In every `BACKLOG.md`, an empty section holds one item,
  `Nothing To Report`.
- A feature, in its `BACKLOG.md`:
  - its description, in a few lines;
  - `## Outline`: its increments, in order, each `<n>. <Name>: <its goal>`,
    in a line or two. One that does not change `docs/` gives its typical plan
    and its work instead. A done one keeps its number and reads
    `<Name> done`;
  - `## Lessons`: one line each, starting with the increments it serves; a
    lesson leaves with the last of them;
  - `## For the human`: one line each.

  A path in it resolves against `docs/` with the feature applied.
- Its patches: `<n>.patch`, a git patch of `docs/`, applying to `docs/` with
  the patches before it. A feature whose increments leave `docs/` unchanged is
  its `BACKLOG.md` alone.
- The open patch: `docs/` with the patches applied, those before it
  staged, and the marker `dev43-open` in the git directory.
