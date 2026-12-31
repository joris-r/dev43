# Backlog

Real-world feedback: see the
[GitHub issues](https://github.com/joris-r/dev43/issues).

## Later

- **Reorganise the documentation**, and prune it, in two independent
  halves: the process (state, transitions, engineering) and the
  specification language (syntax, well-formedness, semantics, advice).
  Its outline is in [reorganise-docs/](reorganise-docs/README.md).
- **Split `check.py`**, one file of 3,300 lines, along the lines of the
  reorganised documentation, its tests unchanged; then the specification
  language and `check.py` specified with Dev43. Open: the place of the
  semantics and the advice. After the documentation.
- **Formal text in backticks**: the form is there to allow, not to forbid.
  In every document, as for the types of `model.md`: text in backticks is
  formal, and the script reports what it cannot read; the rest is free
  text, left to the agents and the human. First case: the triggers of
  `ui.md`. In the AST, a formal node or a free one.
  - Open: tags, paths and clause words formal without backticks; the
    literals in backticks today (file names, commands, routes).
- **Root domain**: `common` is no longer mandatory, nor its name.
  - Without a domain, the top level holds everything, `technical.md`
    included.
  - With domains, exactly one depends on no other: the root. It holds
    `technical.md` (parts, channels) and what every domain shares; what
    spans the domains stays at the top level.
  - The root may be the only domain under the top level, as `common` in
    today's small projects.
- **Fewer tokens in sub-agents**: each agent check, and each round of it,
  starts a fresh sub-agent, which reads everything again. Costly on a small
  increment; useful on a large one, where the contexts are heavy.
  - Lead: one reviewer for the increment, kept from round to round and
    from phase to phase; a fresh one when its context is heavy. It stays
    independent of those who write.
  - Open: what decides, the size of the increment or of the context; the
    cost, to measure first.
- **Agent safety**: secrets in context and commits, commands run, trust
  in added dependencies.
- **Automated review as a means of coverage**: an agent check that
  cites paths, e.g. the running software against the `_design/`
  mockups.
- **Patterns**: the shapes of `docs/specification/patterns.md` as a
  plugin file the specification skill offers.
- **Effect semantics**: study `Effect:` against B substitutions (frame,
  parallel effects, running an operation) on a case study.
- **Soundness bench**, archived: a base project and one mutant per
  check, in [soundness-bench/](soundness-bench/BACKLOG.md).
