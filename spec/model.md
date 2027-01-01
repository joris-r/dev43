# check.py: model

## State

What the script reads and changes in the user's project. The user and the
agents also change these files, with their own tools.

State:
- `specification: /model/specification`, the files of the specification
  folder.
- `ignored: set of string`, the paths of the other files of that folder: those
  that git ignores.
- `staged: /model/specification`, the same folder in the staging area of git.
- `committed: /model/specification`, the same folder in the last commit.
- `features: set of /model/feature`, the folders of the future folder that
  hold a `BACKLOG.md`.
- `open-patch: optional /model/open-patch`, the patch being edited.

## Specification

The content of a specification folder, without the files that git ignores, but
with those whose name ends with `.rej`.

Fields:
- `files: map from string to string`, from the path of each file in the
  folder to its content.

Definitions:
- [applied] `applied(
    s: /model/specification,
    patch: /model/patch
  ): optional /model/specification`:
  `s` with every change of `patch`, placed as `git apply` does, or else by a
  3-way merge; `none` when a change finds no place.
- [all-applied] `all-applied(
    s: /model/specification,
    patches: list of /model/patch
  ): optional /model/specification`:
  - `s` when `patches` is empty;
  - `none` when `applied(s, <first>)` is `none`, `<first>` being the first
    of `patches`;
  - otherwise `all-applied(applied(s, <first>), <rest>)`, `<rest>` being the
    patches after `<first>`.
- [clashing] `clashing(
    s: /model/specification,
    patches: list of /model/patch
  ): optional /model/patch`:
  the first of `patches` such that `all-applied(s, <upto>)` is `none`,
  `<upto>` being the patches up to it, itself included; `none` when there is
  none.
- [unresolved] `unresolved(s: /model/specification): set of string`:
  the paths of the files of `s` whose name ends with `.rej`, or that have a
  line starting with a conflict marker of git, `<<<<<<<` or `>>>>>>>`, alone
  or followed by a space.

## Number

The number of an increment in the outline of a feature.

Subset of:
- `integer`

Invariants:
- [positive] It is 1 or more.

## Patch

One increment of a feature, as a change of the specification: the file
`<number>.patch`.

Fields:
- `number: /model/number`, its increment.
- `change: string`, a git patch, its paths relative to the project.

Definitions:
- [difference] `difference(
    a: /model/specification,
    b: /model/specification
  ): string`:
  the git patch that changes `a` into `b`; empty when they are equal.
- [rebased] `rebased(
    s: /model/specification,
    patches: list of /model/patch
  ): list of /model/patch`:
  - `patches` when it is empty, or when `applied(s, <first>)` is `none`,
    `<first>` being the first of `patches`;
  - `rebased(s, <rest>)` when `applied(s, <first>)` is `s`, `<rest>` being
    the patches after `<first>`;
  - otherwise `<first>` with `difference(s, applied(s, <first>))` as its
    `change`, then `rebased(applied(s, <first>), <rest>)`.

## Feature

A large change specified ahead of time.

Entity:
- `name: string`, the name of its folder.
- `patches: list of /model/patch`, its increments that change the
  specification.

Invariants:
- [ordered] Its `patches` are in the increasing order of their numbers, all
  different.

## Open patch

The patch being edited in the specification folder.

Fields:
- `name: string`, the name of its feature, which may be deleted.
- `number: /model/number`, the number of the patch, which may not exist yet.
- `before: /model/specification`, the specification before the opening.
- `start: /model/specification`, `before` with the patches of the feature
  before `number`.
- `stage: /model/stage`

## Stage

How far the edition of the open patch is. Only a command that stopped before
its end leaves it at another stage than `editing`.

One of:
- `opening`, the patch is being put in the specification folder.
- `editing: /model/specification`, the patch can be edited; the specification
  right after the opening.
- `ending: /model/specification`, the patch is being saved or closed; the
  specification as it was edited.
