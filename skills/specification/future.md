# Form: a future specification

A large change is written ahead in `docs_future/<feature>/`, one
`specify-future` increment per subject (see `dev43:planning`, Scope). It
holds:

- `BACKLOG.md`;
- `<n>.patch` for each increment `n` of the outline that changes
  `docs/`: a git patch of `docs/`, applying to `docs/` with the
  patches before it. `docs/` is closed after each patch.

The script `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py"` handles
the patches; the human runs the same with `/dev43:open`,
`/dev43:save` and `/dev43:close`:

- `open <feature> [<n>]` applies the patches before `n` to `docs/`,
  then `<n>.patch`, a new one if absent; by default the first patch.
  Edit `docs/` as a plain specification, in the forms of this skill.
  The patches before `n` are staged, so `git diff -- docs` shows
  `<n>.patch` and the edits alone. It refuses when changes of `docs/`
  are staged: they are the human's, ask.
- `save` writes the edits into `<n>.patch`, restores `docs/` and
  rebases the later patches. It names the first one that no longer
  applies: open it, resolve the conflict markers or the `.rej` files
  in `docs/`, and save.
- `close` restores `docs/` without saving: the edits are discarded, the
  patches stay as they were.
- Both unstage `docs/`, whatever was staged there since.
- One feature is open at a time, and none at a commit.
- `render <feature> [<dir>] [--to <n>]` writes `docs/` with the
  patches up to `n` applied, leaving `docs/` as it is.

Inserting an increment renumbers the later ones, their patches with
them. A path in `docs_future/<feature>/BACKLOG.md` resolves against
`docs/` with the feature applied; under `## Changes of behavior`, of a
migration, also against `docs/` before the increment.

`docs_future/<feature>/BACKLOG.md`:

- the feature's description, in a few lines;
- `## Outline`: the increments that build the feature, in order, each
  `<n>. <Name>: <its goal>`, in a line or two. An increment that
  does not change `docs/` has no patch, and gives its typical plan
  (`code-only`, `tests-only`, `fix` or `migrate`) and its work instead.
  A feature made only of such increments is its `BACKLOG.md` alone. A done
  increment keeps its number, reads `<Name> done` and has no patch;
- `## Lessons`: what the increments taught that a later one needs,
  one line each, starting with the increments it serves; a lesson
  leaves with the last of them;
- `## For the human`: under supervision, what the human reviews at the
  end, one line each: the rulings of the orchestrator, and the
  retrospective points on the project and the process they would act
  on.

Below, the `BACKLOG.md` of the feature `tags` of the CLI in
[cli.md](cli.md), next to its `1.patch` and `2.patch`. Match its form,
not its content.

````markdown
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
````
