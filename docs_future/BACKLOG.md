# Backlog

Real-world feedback: see the
[GitHub issues](https://github.com/joris-r/dev43/issues).

## Later

- **Rename `No answer:` into `Failure:`** in `ui.md`, and
  `Default no answer:` into `Default failure:`: the clause also answers a
  failed fetch, which is an answer, and the two other interfaces already say
  `Failure:`. Every `ui.md` changes: a step of `dev43:migrate`.
- **A failed send on screen**: an example of a protocol, from the
  distributed parts: see
  [distributed-parts/](distributed-parts/README.md#a-case-to-write-a-failed-send-on-screen).
- **Agent safety**: secrets in context and commits, commands run, trust
  in added dependencies.
- **Automated review as a means of coverage**: an agent check that
  cites paths, e.g. the running software against the `_design/`
  mockups.
- **Patterns**: the shapes of `docs/specification/patterns.md` as a
  plugin file the specification skill offers.
- **Effect semantics**: study `Effect:` against B substitutions (frame,
  parallel effects, running an operation) on a case study.
- **Architecture of `check.py`**: one file of 3,300 lines; split it, e.g.
  one module per kind of document, its tests unchanged.
- **Soundness bench**, archived: a base project and one mutant per
  check, in [soundness-bench/](soundness-bench/BACKLOG.md).
