# Patch

A future feature becomes a standard git patch of `docs/`, read and
edited by applying it to `docs/`. Replaces the `×`/`…` format: a
major version, 5.0.0. Waits on the pending v4.x changes. Design in
[design.md](design.md).

## Outline

1. Script: `check.py open`, `save`, `render` and the checks on the
   patch.
2. Commands: `/dev43:open <feature>`, `/dev43:save`.
3. Skills: specification (`future.md` and the `future` shape),
   planning, supervise, soundness, core; README.
4. Migration: a `dev43:migrate` step turning each feature into its
   patch.
