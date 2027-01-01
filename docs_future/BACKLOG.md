# Backlog

Real-world feedback: see the
[GitHub issues](https://github.com/joris-r/dev43/issues).

## At the next release

- **Record of the open patch**: for a project below the root of its git
  repository, its name is now `dev43-open-<key>`.
  - Changelog: save or close any open patch before updating; the new version
    does not see one opened with 5.1.1.
  - Correct `docs/process/state.md`, "The open patch", which gives only
    `dev43-open`.

## Later

- **One temporary folder per sub-agent**: each gets its own, named in its
  instructions, and cleans up only there. In a shared one, an agent deleted
  files that may have been another's.
- **Split `check.py`**, one file of 3,300 lines, along the lines of the
  reorganised documentation, its tests unchanged; then the specification
  language and `check.py` specified with Dev43. Open: the place of the
  semantics and the advice. The checks on the features and the tests are in
  [split-check/](split-check/checks.md).
- **Formal text in backticks**: the form is there to allow, not to forbid.
  In every document, as for the types of `model.md`: text in backticks is
  formal, and the script reports what it cannot read; the rest is free
  text, left to the agents and the human. First case: the triggers of
  `ui.md`. In the AST, a formal node or a free one.
  - Open: tags, paths and clause words formal without backticks; the
    literals in backticks today (file names, commands, routes).
- **Arguments of a definition as list items**: one item per argument, as
  the fields of a type, in place of a signature broken over several lines in
  its backticks, hard to read.
  - Open: the place of the result type and of the rule; whether a short
    signature stays on one line.
- **Fewer tokens in sub-agents**: each agent check, and each round of it,
  starts a fresh sub-agent, which reads everything again. Costly on a small
  increment; useful on a large one, where the contexts are heavy.
  - Lead: one reviewer for the increment, kept from round to round and
    from phase to phase; a fresh one when its context is heavy. It stays
    independent of those who write.
  - Open: what decides, the size of the increment or of the context; the
    cost, to measure first.
- **Tests of existing code and other languages**: `check.py` does not read
  comments in `--`, `;`, `%`, `'` or `(* *)`; it takes a URL in a comment,
  e.g. `/api/users`, for a citation; it reads only the files with `test` in
  their path, so neither `login.spec.ts` nor the tests inside a Rust source
  file. To do when a project needs it.
  - Leads: an explicit mark before a citation; a key `tests` in
    `.dev43.toml`.
- **Dev43 on a part of a project**: `/dev43:init` adds to `CLAUDE.md` lines
  that load `dev43:core` for any work. When only some folders follow Dev43,
  the lines name them, and the skill loads only for work there. Found on
  this repository, where only `check.py` follows Dev43.
  - Open: whether `init` asks for the folders; the description of
    `dev43:core`, which says to load it at the start of every session.
- **No mark on a comment of a test**: in an increment without a Tests phase,
  `dev43:implementation` asks a mark on every edit of a test file, even of a
  comment, which leaves nothing to rule on. Exempt the edits of comments
  that cite no path. Found in `parallel-tests`, on this repository.
- **Agent safety**: secrets in context and commits, commands run, trust
  in added dependencies.
- **Automated review as a means of coverage**: an agent check that
  cites paths, e.g. the running software against the `_design/`
  mockups.
- **Effect semantics**: study `Effect:` against B substitutions (frame,
  parallel effects, running an operation) on a case study.
- **Soundness bench**, archived: a base project and one mutant per
  check, in [soundness-bench/](soundness-bench/BACKLOG.md).
