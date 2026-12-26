# Writing security.md

## Logic

The threat model says what is protected, from whom, and where an
attacker can act; then, for each threat, what stops it or what the human
accepts. The human owns the risk; you bring the expertise.

It is closed: an actor gets from an asset what the operations are meant to
give them, and what `Accepted:` says; anything more is a defect. The pairs
of `Exposes:` are the finite list to cover: once each has a threat or
trust, stop.

The mitigation itself is behavior, stated and tested where it lives: a
case, an answer, a `!` rule of `technical.md`. This document only points
to it.

## With the human

Once the model and the operations of the change are agreed, compare them
with `security.md`. A new asset, actor, entry point or boundary brings
threats: derive them from the model and the operations. The catalogs of
the field (STRIDE, OWASP) help you search, never to copy. The human rules
on each, mitigated or accepted, and on each new asset, actor, boundary and
item of `Trust:`: never add one to find more threats. Ask in plain words:
what an attacker gains, how likely it is, what the mitigation costs.

## Form

```
Assets:
- <Asset>: <what it is, and what is protected in it>.

Actors:
- <Actor>: <who they are, and what they can do>.

Trust:
- <Actor>: <the assets they are trusted with, or every asset>.

## <Boundary>

Exposes:
- <Assets>, for <actors>: <through what>.

Threats:
- [<tag>] <What an actor does to an asset.>
  - Mitigated: <how, in a few words>.
    - <path of a statement or a section that mitigates it>
  - Accepted: <what the actor still gets, and its bound>.
```

With nothing to defend: `Assets:`, then `- None: <why>.`

## Constraints

- `Trust:`, `Exposes:` and the threats use the names of `Assets:` and
  `Actors:`.
- `Mitigated:` alone says the actor cannot do it at all, as long as its
  paths hold. When something remains, `Accepted:` follows and says all of
  it. The words after `Mitigated:` say what its paths state.
- The paths of a mitigation are enough by themselves, and each is needed.
  What it also relies on becomes a statement where it belongs, e.g. a `!`
  rule of `technical.md`.
- Assumed, never written: the dependencies, the platform and the
  cryptography do what they claim; a negligible chance is none. A project
  that doubts one writes a threat for it.
- `Trust:` means that whatever the actor does to these assets is no
  threat. It gives no right, and does not cover who steals their session.
- A nested path is a statement or a section, never a threat. The text of
  a ruling may refer to another: `as /security/own-browser/stolen-session
  says`.
- A definition mitigates nothing: when operations share a guard, cite the
  case of each one that reaches the asset.
- `Exposes:` pairs each asset an operation reachable there reads or
  changes with the actors who reach it, by right or by an attack. A threat
  of the boundary covers each pair, or `Trust:` does.
- A threat covers a pair whatever the ways to attack, and may cover
  several pairs.
- A threat on several boundaries is one threat on each.
- A threat is tagged `!`, unless an abuse scenario plays it.
- The top level always has a `security.md`. A domain may have its own,
  for the threats on its assets; a threat there sits under a boundary of
  its own file, or under a section named as a boundary of a domain it
  depends on, whose `Exposes:` gives the assets it adds there.

## Advice

- Write one threat per pair or group of pairs. Split it only when the human
  could rule otherwise on a part, or when an abuse scenario plays a part.
