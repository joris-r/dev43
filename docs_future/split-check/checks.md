# Script checks

What `check.py` checks on the features and on the tests, for whoever changes
the script. The conditions on the documents of a specification are in
[docs/specification/](../../docs/specification/README.md#well-formedness), under
Well-formedness of each. It waits for the split of `check.py`, in the
[backlog](../BACKLOG.md).

The agents do not read this list: each finding says what is wrong, and where.

- `check.py spec` reads `docs/`, then `docs/` with the patches of each
  feature applied one after the other. Its checks are those of the
  documents and those of the [features](#features). After a patch, it reports
  only what the patch brings. It also lists each changed operation, with its
  dependent domains and its refinements: they are the input of the soundness
  check.
- `check.py tests` reads the comments of the test files: [Tests](#tests).

A finding starts with the name of its check, e.g. `[paths]`, and makes the
script fail; a notice does not. A rule of the form that has no line here is
left to the agents.

## Features

### [paths]

- Every path cited in the `BACKLOG.md` of a feature resolves. Under its
  `## Changes of behavior`, a path of `docs/` before the increment resolves
  too.
- `docs/` cites nothing in `docs_future/`.

### [overlap]

- Each patch of a feature applies to `docs/` with the patches before it.

The checks of the documents also run after each patch, but for four
that read only `docs/` as it is: the citation of `docs_future/`, a document
both a file and a folder, the mockups, and [reach].

### [outline]

- A feature has a `BACKLOG.md`.
- Each patch is an increment of its outline, not done.
- An increment without a patch names its typical plan, `code-only`, `tests-only`,
  `fix` or `migrate`, or reads `<Name> done`.

### [open]

- No increment is open in `docs/`.

## Tests

`check.py tests` reads the files it is given, or by default each file with
`test` in its path, outside `docs/` and `docs_future/`. A citation is in a
comment; in a `.py` file, a `#` in a string starts none.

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
