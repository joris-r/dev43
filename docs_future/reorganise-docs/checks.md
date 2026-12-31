# Script checks

Work in progress: pass 7 moves the conditions of each document into it. What is
left goes to the split of `check.py`, in the [backlog](../BACKLOG.md).

What `check.py` checks, for whoever changes the form or the script. The
agents do not read this list: each finding says what is wrong, and where.
The conditions on every document are in
[README.md](../../docs/specification/README.md#well-formedness), those of the
model, the operations, the migrations and the interfaces in their documents;
here are those of the other documents, of the features and of the tests.

- `check.py spec` reads `docs/`, then `docs/` with the patches of each
  feature applied one after the other. Its checks are those of the
  documents and all the sections below but the last. After a patch, it reports
  only what the patch brings. It also lists each changed operation, with its
  dependent domains and its refinements: they are the input of the soundness
  check.
- `check.py tests` reads the comments of the test files: [Tests](#tests).

A finding starts with the name of its check, e.g. `[paths]`, and makes the
script fail; a notice does not. A rule of the form that has no line here is
left to the agents.

## Other documents

### [form]

- In `_design/`, only `general.md` is read: it has the form of `design.md`.

### [protocols]

- A protocol has `Goal:` and `How:`.
- A tag is only on an item of `Breaks:`.

### [contents]

- There are no tags.
- Each text has `Goal:`, and another document cites it.

### [technical]

In each `technical.md`:

- A tag starts with `!`, and is on an item of `Stack:`, `Channels:` or
  `Conventions:`.
- That of a domain or of the top level has only `Conventions:`.
- That of `common` has `Test levels:`, `Test budget:` and `Checks:`, with
  a `Full:` item, and `Stack:`, in its anonymous section or in every part.

With one part, there is no section for it, unless `Channels:` says how its
instances exchange messages, and no `Part:` anywhere. With sections of parts:

- The `technical.md` of `common` has `Architecture:` and `Channels:`, and each
  part has a description and `Instances:`, with one item.
- Each interface has `Part:`, its one part, but one of `common` that has only
  its anonymous section.

### [security]

- Each asset and each actor is `<name>: <text>`, its name given once.
- An item of `Trust:` starts with an actor of its domain or of those it
  depends on, any at the top level.
- A threat is a tagged item of `Threats:`, in the section of a boundary.
- A section with `Exposes:` is a boundary. One without it names a boundary
  of a domain its own depends on, any at the top level.
- A threat has `Mitigated:`, with a path, `Accepted:`, or both in this
  order.
- A nested path cites a statement or a section, never a threat.

### [performance]

- `performance.md` is only at the top level.
- Each limit of `Response times:` has a tag, and nothing else has one.
- A path in a limit or under `Load:` is of a page of `ui.md` or a call of
  `api.md`, and in one limit only.

### [scenarios]

- There are no tags.
- A scenario has `Steps:`, a numbered list.
- A path under `Plays:` is a threat with `Mitigated:`, its tag without `!`.

## Features

### [paths]

- Every path cited in the `BACKLOG.md` of a feature resolves. Under its
  `## Changes of behavior`, a path of `docs/` before the increment resolves
  too.
- `docs/` cites nothing in `docs_future/`.

### [overlap]

- Each patch of a feature applies to `docs/` with the patches before it.

The checks of the sections above also run after each patch, but for three
that read only `docs/` as it is: the citation of `docs_future/`, a document
both a file and a folder, and [reach].

### [outline]

- A feature has a `BACKLOG.md`.
- Each patch is an increment of its outline, not done.
- An increment without a patch names its shape, `code-only`, `tests-only`,
  `fix` or `migrate`, or reads `<Name> done`.

### [open]

- No increment is open in `docs/`.

## Tests

`check.py tests` reads the files it is given, or by default each file with
`test` in its path, outside `docs/` and `docs_future/`.

### [coverage]

- Every path a test cites resolves.
- Every tag without `!`, every event and every scenario has a test.
- No test cites a tag with `!`. To explain a setup, a comment may cite its
  section.
- An `unspecified` case, and the line of an interface answering it, have no
  test.

Some tests cover more than the path they cite:

- the test of a scenario covers the threats it plays;
- the test of a case that a refinement takes as it is, by `applies.`,
  covers the case of the operation refined.

### [recite]

`check.py recite <feature>` reads the same files, and the `paths.txt` of
a feature: the paths that move, `<old> -> <new>` on each line.

- Each line is well formed, and an old path has one line.
- Each new path resolves in `docs/` with the feature applied.
- Every path a test cites resolves there, or has a line.
