# Design

## Format

`docs_future/<feature>/` holds `BACKLOG.md` and `spec.patch`, the
output of `git diff --binary -- docs/`. Its `index` lines let
`git apply --3way` rebase it on a changed `docs/`. One patch per
feature.

## Commands

Thin wrappers on `check.py`, used by the human and the agents.

- `/dev43:open <feature>`: `docs/` clean and no feature open; applies
  the patch with `--3way`, unstaged, and writes a marker in
  `.git/dev43-open`. A conflict shows as markers in `docs/`.
- `/dev43:save`: writes `git diff -- docs/` (worktree against index)
  into the open feature's `spec.patch`, restores `docs/`, removes the
  marker.

## Uses

- Write or update a feature: open, edit `docs/` as a plain
  specification, save.
- Integrate an increment: open, stage its part (`git add -p`), save;
  the patch keeps the rest.
- Read a feature: open, read the git diff.

## Checks

- `check.py spec` flags an open feature, so no commit carries it.
- [overlap]: every patch passes `git apply --check`.
- Outline: a feature's sections come from the diff of its rendered
  tree.
- `render <feature> <dir>` stays, for the soundness sub-agent, which
  leaves `docs/` untouched.

## Accepted cost

A diff of a patch reads badly in `git log`; the feature is read by
opening it.
