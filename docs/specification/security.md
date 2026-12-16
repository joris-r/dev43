# security.md

The threat model: what the software protects, from whom, and where
trust changes; then each threat, mitigated by statements of behavior
or accepted by the human.

## Skeleton

```
# Security

## Assets

- <What the software protects.>

## Actors

- <Whom it defends against.>

<Who> trust <whom>.

## Boundaries

- <Name>: <what it exposes>, for <whom>.

## Threats

### <Boundary>

- [<tag>] <A threat on an asset.>
  - Mitigated: <how, in a few words>.
    - <path of a statement or a section that mitigates it>
  - Accepted: <what the attacker still gets, and its bound>.
```

## Sections

- `## Assets`, `## Actors`, `## Boundaries`, then `## Threats`.
- `## Assets` and `## Actors` are lists, untagged.
- A trust line follows the list of actors, untagged: `The managers
  of an association trust each other.` A pair it covers needs no
  threat.
- `## Boundaries`: one line per boundary, its name first, then what
  it exposes and the actors at it: `- Share link: the shared
  schedule, for whoever holds the link.`
- `## Threats`: one `###` group per boundary that has threats, named
  after it, in the order of `## Boundaries`. A threat across several
  boundaries is split into one per boundary, each with its own tag.

## Where it lives

- The top level always has one `security.md`. With nothing to
  defend, a few lines say so. Empty, it is not written yet.
- A domain may have its own, for the threats on its own assets. Each
  of its sections is optional.
- It adds to the top-level one and never contradicts it.
- A threat sits under a boundary of its own `security.md`, or of the
  `security.md` of a domain it depends on; a threat of the top level,
  under any. Boundaries and actors several domains share go in a
  domain they depend on.
- A domain's threat cites the statements of its domain and of the
  domains it depends on.

## Threats

- A threat is one tagged line on an asset, then its ruling in nested
  items:
  - `Mitigated: <how, in a few words>.`, then one nested item per
    path of a statement that mitigates it, or of a section, which
    stands for every statement under it;
  - `Accepted: <what the attacker still gets, and its bound>.`
  - A partial ruling has both.
- The words after `Mitigated:` say what its paths state, without
  restating them; the statements hold the detail.
- The text of a ruling may refer to another threat's ruling, by its
  path: `as /security/threats/own-browser/stolen-session says`. Its
  nested paths are statements of behavior, never a threat.
- A mitigation is stated where its behavior lives, e.g. a case of
  `operations.md`, an answer of `api.md`, a `!` rule of
  `technical.md`, and tested like any other statement. One that
  depends on something running, e.g. a cron job, cites `api.md`.

## What it holds

- By the silver rule, only the threats where another choice would
  matter to the human.
- Each actor at a boundary, and each asset that an operation
  reachable across it reads or changes for that actor: a threat of
  that boundary covers the pair, unless a trust line does.

## Coverage

- A threat is covered by the test of an abuse scenario that plays
  it: its `Plays:` line cites the threat's path, e.g.
  `/security/threats/public/guess`.
- A threat no scenario plays is tagged `!`: `[!enumeration]`. Its
  mitigation is covered by the tests of the statements it cites.

A web application where associations share a schedule; an abuse
scenario plays `[guess]`:

```
# Security

## Assets

- The schedule of each association: who may read it, and who may
  change it.
- The users' emails.

## Actors

- An anonymous attacker on the internet.
- A member of another association.
- A volunteer acting beyond their role.
- Someone with access to a user's inbox.

The managers of an association trust each other.

## Boundaries

- Public: the public pages and actions, for anyone.
- Association: the pages and actions of an association, for its
  members, as volunteer or manager.
- Inbox: the email inbox, which receives the sign-in codes, for
  whoever can read it.

## Threats

### Public

- [guess] An attacker guesses a token or a session id.
  - Mitigated: tokens and session ids too long to guess.
    - /technical/conventions/token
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

### Association

- [!other-association] A user who is not a member reads or changes an
  association.
  - Mitigated: every operation of an association refuses
    non-members.
    - /accounts/operations/general/member
- [!volunteer] A volunteer runs an operation of the managers.
  - Mitigated: the managers' operations refuse volunteers.
    - /accounts/operations/general/manager
- [!former-member] A removed member keeps reaching the association
  with their session.
  - Mitigated: removal ends the membership, which the mitigation of
    /security/threats/association/other-association then refuses.
    - /accounts/operations/remove-member

### Inbox

- [!inbox-code] Someone with access to the inbox signs in with a code
  from it.
  - Mitigated: a code lasts 30 minutes and one sign-in.
    - /accounts/operations/request-sign-in-code/sent
    - /accounts/operations/sign-in-by-code/signed-in
  - Accepted: the user's account, by asking for a code while reading
    the inbox.
```
