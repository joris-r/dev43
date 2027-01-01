# Root domain

For 5.1. `common` is no longer mandatory, nor its name. The rule is in
[docs/specification/README.md](../../docs/specification/README.md),
"Domains": the root is the top level without a domain, else the one domain
that depends on no other.

Decided:

- The root may be an ordinary domain: what the anonymous section of its
  interfaces says still holds for every domain.
- New projects start flat. A current project changes nothing.
- No new check or step for a flat project that gets its first domain.

## Done

1. `docs/specification/`, and the examples 01, 02 and 04 made flat.
2. `scripts/check.py` and its tests: the root is computed from `Depends on:`.
   Without exactly one root, `spec` and `tests` report it and stop.

## Next

3. The skills: `grep -rn common skills`.
   - `core` defines the root; the others say "the `technical.md` of the
     root".
   - `specification/cli.md` and `web.md`, the templates, become flat, as the
     examples 01 and 02.
   - `migrate`: To 5.0 no longer asks for `common`; To 5.1 says that going
     flat is optional, and gives the change of paths, the patches included.
