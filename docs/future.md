# docs_future/

The work ahead of a Dev43 project: the project backlog, and the large
changes written ahead of the specification, one folder per feature.

## Layout

```
docs_future/
  BACKLOG.md            the project backlog
  <feature>/
    BACKLOG.md          description, ## Outline, ## Lessons, ## For the human
    <n>.patch           git patch of docs/ for increment n
```

`.dev43.toml`, at the project root, may declare other folders than
`docs/` and `docs_future/`.

## The project backlog

- `docs_future/BACKLOG.md` lists the candidate increments, one short
  line each, that the human reads in seconds.
- An entry is added only with the human's approval.

## A future feature

- A large change is written ahead in `docs_future/<feature>/`, one
  `specify-future` increment per subject.
- It holds its `BACKLOG.md`, and `<n>.patch` for each increment `n`
  of the outline that changes `docs/`: a git patch of `docs/`,
  applying to `docs/` with the patches before it.
- `docs/` is closed after each patch.
- Inserting an increment renumbers the later ones, their patches with
  them.
- A path in the feature's `BACKLOG.md` resolves against `docs/` with
  the feature applied.

## The BACKLOG.md of a feature

- The feature's description, in a few lines.
- `## Outline`: the increments that build the feature, in order, each
  `<n>. <Name>: <its goal>`, in a line or two.
  - An increment that does not change `docs/` has no patch, and gives
    its shape, `code-only`, `tests-only`, `fix` or `migrate`, and its
    work instead.
  - A feature made only of such increments is its `BACKLOG.md` alone.
  - A done increment keeps its number, reads `<Name> done` and has no
    patch.
- `## Lessons`: what the increments taught that a later one needs,
  one line each, starting with the increments it serves; a lesson
  leaves with the last of them.
- `## For the human`: under supervision, what the human reviews at the
  end, one line each: the rulings of the orchestrator, and the
  retrospective points on the project and the process they would act
  on.

## Working on the patches

- `/dev43:open <feature> [<n>]` applies the patches before `n` to
  `docs/`, then `<n>.patch`, a new one if absent; by default the first
  patch. `docs/` is then edited as a plain specification. The patches
  before `n` are staged, so `git diff -- docs` shows `<n>.patch` and
  the edits alone. It refuses when changes of `docs/` are staged.
- `/dev43:save` writes the edits into `<n>.patch`, restores `docs/`
  and rebases the later patches. It names the first one that no
  longer applies: open it, resolve the conflict markers or the `.rej`
  files in `docs/`, and save.
- `/dev43:close` restores `docs/` without saving: the edits are
  discarded, the patches stay as they were.
- Both unstage `docs/`, whatever was staged there since.
- One feature is open at a time, and none at a commit.
- `check.py render <feature> [<dir>] [--to <n>]` writes `docs/` with
  the patches up to `n` applied, in a new temporary folder by default,
  leaving `docs/` as it is.

## Example

The `BACKLOG.md` of a feature `tags` of a todo CLI, next to its
`1.patch` and `2.patch`:

```markdown
# Tags

Tasks get tags, and the list can be filtered by one.

## Outline

1. Tagging: a task gets and loses tags, one at a time; texts lose
   their `#`.
2. Filtering: the list shows the tags and filters by one; the
   shopping scenario.
3. Fixtures: `tests-only`, the list tests share one store.

## Lessons

- Nothing To Report
```
