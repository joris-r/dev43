# Backlog

Real-world feedback: see the
[GitHub issues](https://github.com/joris-r/dev43/issues).

## Before 5.0

### Migration

- **Trial on Gilda** (`/home/joris/DEV/perso/gilda/`), by patches, by the
  human; fix what it shows. Then 5.0.0.

### Form

- **Form of the specification**: state always written, free paragraph,
  `technical.md` in `common`, an event as a sub-section of its page,
  a trigger by operation, a shared answer named a default, in
  [spec-form/](spec-form/BACKLOG.md).

## Later

- **Agent safety**: secrets in context and commits, commands run, trust
  in added dependencies.
- **Automated review as a means of coverage**: an agent check that
  cites paths, e.g. the running software against the `_design/`
  mockups.
- **Concurrency** in the process, including the load of concurrent
  requests in `performance.md`.
- **Parts with a state of their own**: two servers, each with its
  database, whose copies may lag. Today all the parts share one state.
  With it, a send from one to the other, its answers checked against the
  call of `api.md`, as `outbound.md` had until beta 56.
- **Failed send on screen**: `ui.md` or `api.md` reacting to the failure
  of a send of `outbound.md`, e.g. "We couldn't send the code."
- **Patterns**: the shapes of `docs/specification/patterns.md` as a
  plugin file the specification skill offers.
- **Server-rendered UI**, e.g. htmx: how `api.md` answers with HTML
  without restating `ui.md`, and whether such a page is a part.
- **Effect semantics**: study `Effect:` against B substitutions (frame,
  parallel effects, running an operation) on a case study.
- **Architecture of `check.py`**: one file of 3,200 lines; split it, e.g.
  one module per kind of document, its tests unchanged.
- **Soundness bench**, archived: a base project and one mutant per
  check, in [soundness-bench/](soundness-bench/BACKLOG.md).
