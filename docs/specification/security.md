# security.md

The threat model: what the software protects, from whom, and where
trust changes; then each threat, mitigated by statements of behavior
or accepted by the human.

## Skeleton

```
# <domain>: security

Assets:
- <What the software protects.>

Actors:
- <Whom it defends against.>

Trust:
- <Who> trust <whom>.

## <Boundary>

Exposes:
- <What it exposes>, for <whom>.

Threats:
- [<tag>] <A threat on an asset.>
  - Mitigated: <how, in a few words>.
    - <path of a statement or a section that mitigates it>
  - Accepted: <what the attacker still gets, and its bound>.
```

## Sections

- The anonymous section holds `Assets:`, `Actors:` and `Trust:`, in
  this order, untagged.
- `Trust:` holds the pairs of actors that trust each other: `The
  managers of an association trust each other.` A pair it covers
  needs no threat.
- Then one section per boundary, named after it: `Exposes:`, what it
  exposes and the actors at it, then `Threats:`, when it has some.
- A threat across several boundaries is split into one per boundary,
  each with its own tag. Its path is `/security/<boundary>/<tag>`.

## Where it lives

- The top level always has one `security.md`. With nothing to
  defend, its `Assets:` has one item, `None: <why>.` Empty, it is not written yet.
- A domain may have its own, for the threats on its own assets. Each
  of its clauses and sections is optional.
- It adds to the top-level one and never contradicts it.
- A threat sits under a boundary of its own `security.md`, or of the
  `security.md` of a domain it depends on, in a section of the same
  name holding only `Threats:`; a threat of the top level, under any.
  Boundaries and actors several domains share go in a domain they
  depend on.
- A domain's threat cites the statements of its domain and of the
  domains it depends on.

## Threats

- A threat is one tagged item on an asset, then its ruling in nested
  items:
  - `Mitigated: <how, in a few words>.`, then one nested item per
    path of a statement that mitigates it, or of a section, which
    stands for every statement under it;
  - `Accepted: <what the attacker still gets, and its bound>.`
  - A partial ruling has both.
- The words after `Mitigated:` say what its paths state, without
  restating them; the statements hold the detail.
- The text of a ruling may refer to another threat's ruling, by its
  path: `as /security/own-browser/stolen-session says`. Its
  nested paths are statements of behavior, never a threat.
- A mitigation is stated where its behavior lives, e.g. a case of
  `operations.md`, an answer of `api.md`, a `!` rule of
  `technical.md`, and tested like any other statement. One that
  depends on something running, e.g. a cron job, cites `api.md`.
- An operation an actor reaches across a boundary has a case saying
  who may run it:
  ``[owner] When `item.user` is not `visitor.session.user`.``
- A definition mitigates nothing: the guards that call it do. A threat
  cites the case of each operation that refuses, among those that
  reach its asset.

## What it holds

- By the silver rule, only the threats where another choice would
  matter to the human.
- Each actor at a boundary, and each asset that an operation
  reachable across it reads or changes for that actor: a threat of
  that boundary covers the pair, unless `Trust:` does.

## Coverage

- A threat is covered by the test of an abuse scenario that plays
  it: its `Plays:` cites the threat's path, e.g.
  `/security/public/guess`.
- A threat no scenario plays is tagged `!`: `[!enumeration]`. Its
  mitigation is covered by the tests of the statements it cites.

A web application where associations share a schedule; an abuse
scenario plays `[guess]`:

```
# Schedule: security

Assets:
- The schedule of each association: who may read it, and who may
  change it.
- The users' emails.

Actors:
- An anonymous attacker on the internet.
- A member of another association.
- A volunteer acting beyond their role.
- Someone with access to a user's inbox.

Trust:
- The managers of an association trust each other.

## Public

Exposes:
- The public pages and actions, for anyone.

Threats:
- [guess] An attacker guesses a token or a session id.
  - Mitigated: tokens and session ids too long to guess.
    - /technical/general/token
- [!enumeration] Someone who knows an email learns whether it has an
  account.
  - Accepted: Sign in tells whether it has an account.
- [!code-guess] An attacker tries sign-in codes against an email.
  - Mitigated: a code lasts 5 wrong tries, and an email gets at most
    5 codes an hour.
    - /accounts/operations/sign-in-by-code/invalid
    - /accounts/operations/request-sign-in-code/too-many
  - Accepted: 5 codes an hour, 5 tries each, for each email, against
    a million codes.

## Association

Exposes:
- The pages and actions of an association, for its members, as
  volunteer or manager.

Threats:
- [!other-association] A user who is not a member reads or changes an
  association.
  - Mitigated: every operation of an association refuses
    non-members.
    - /planning/operations/show-schedule/not-member
    - /planning/operations/take-shift/not-member
    - /planning/operations/add-shift/not-member
- [!volunteer] A volunteer runs an operation of the managers.
  - Mitigated: the managers' operations refuse volunteers.
    - /planning/operations/add-shift/volunteer
    - /accounts/operations/remove-member/volunteer
- [!former-member] A removed member keeps reaching the association
  with their session.
  - Mitigated: removal ends the membership, which the mitigation of
    /security/association/other-association then refuses.
    - /accounts/operations/remove-member

## Inbox

Exposes:
- The email inbox, which receives the sign-in codes, for whoever can
  read it.

Threats:
- [!inbox-code] Someone with access to the inbox signs in with a code
  from it.
  - Mitigated: a code lasts 30 minutes and one sign-in.
    - /accounts/operations/request-sign-in-code/sent
    - /accounts/operations/sign-in-by-code/signed-in
  - Accepted: the user's account, by asking for a code while reading
    the inbox.
```
