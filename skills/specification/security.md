# Writing security.md

## Logic

The threat model says what is protected, from whom, and where an
attacker can act; then, for each threat, what stops it or what the human
accepts. The human owns the risk; you bring the expertise.

The mitigation itself is behavior, stated and tested where it lives: a
case, an answer, a `!` rule of `technical.md`. This document only points
to it.

## With the human

Once the model and the operations of the change are agreed, compare them
with `security.md`. A new asset, actor, entry point or boundary brings
threats: derive them from the model and the operations. The catalogs of
the field (STRIDE, OWASP) help you search, never to copy. The human rules
on each, mitigated or accepted. Ask in plain words: what an attacker
gains, how likely it is, what the mitigation costs.

## Form

```
Assets:
- <What the software protects.>

Actors:
- <Whom it defends against.>

Trust:
- <Who> trust <whom>.

## <Boundary>

Exposes:
- <What is reachable there>, for <whom>.

Threats:
- [<tag>] <A threat on an asset.>
  - Mitigated: <how, in a few words>.
    - <path of a statement or a section that mitigates it>
  - Accepted: <what the attacker still gets, and its bound>.
```

With nothing to defend: `Assets:`, then `- None: <why>.`

## Constraints

- A threat has `Mitigated:`, `Accepted:`, or both when the mitigation is
  partial. The words after `Mitigated:` say what its paths state.
- A nested path is a statement or a section, never a threat. The text of
  a ruling may refer to another: `as /security/own-browser/stolen-session
  says`.
- A definition mitigates nothing: when operations share a guard, cite the
  case of each one that reaches the asset.
- For each actor at a boundary, and each asset an operation reachable
  there reads or changes for that actor: a threat covers the pair, or
  `Trust:` does. Within that, only the threats where the human could
  choose otherwise.
- A threat on several boundaries is one threat on each.
- A threat is tagged `!`, unless an abuse scenario plays it.
- The top level always has a `security.md`. A domain may have its own,
  for the threats on its assets; a threat there sits under a boundary of
  its own file, or under a section named as a boundary of a domain it
  depends on, holding only `Threats:`.
