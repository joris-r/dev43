# security.md

The threat model: what the software protects, from whom, and where
trust changes; then each threat, mitigated by statements of behavior
or accepted by the human.

It is closed: an actor gets from an asset what the operations are meant
to give them, and what `Accepted:` says. Anything more is a defect: a
threat is missing, or a mitigation does not hold.

## Syntax

### Skeleton

```
Assets:
- <Asset>: <what it is, and what is protected in it>.

Actors:
- <Actor>: <who they are, and what they can do>.

Trust:
- <Actor>: <the assets they are trusted with>.

## <Boundary>

Exposes:
- <Assets>, for <actors>: <through what>.

Threats:
- [<tag>] <What an actor does to an asset.>
  - Mitigated: <how, in a few words>.
    - <path of a statement or a section that mitigates it>
  - Accepted: <what the actor still gets, and its bound>.
```

- The anonymous section holds the assets, the actors and the trust, untagged.
- Then comes one section per boundary, a place where someone the software does
  not control reaches it, named after it.
- The top level always has a `security.md`. With nothing to defend, its
  `Assets:` has one item, `None: <why>.` Empty, it is not written yet.
- That of a domain is optional, and so is each of its clauses and sections.

### Assets, actors and exposures

- Each asset and each actor has a name, which `Trust:`, `Exposes:` and
  the threats use, in the form their sentence needs.
- An item of `Exposes:` pairs each of its assets with each of its actors.
  After the colon, it may say through what: the pages, a file, an email.

### Threats

- A threat is one tagged item, which says what an actor does to an asset,
  then its ruling in nested items: `Mitigated:`, `Accepted:`, or both, in this
  order. It may cover several actors or several assets.
- The words after `Mitigated:` say what its paths state, without
  restating them; the statements hold the detail. A path of a section stands
  for every statement under it.
- The text of a ruling may refer to the ruling of another threat, by its
  path: `as /security/own-browser/stolen-session says`. Its nested paths are
  never a threat.
- A threat that no scenario plays has a `!`: `[!enumeration]`.

### Grammar

The notation is the one of [README.md](README.md#grammar), as is `tag`. In
`_security/`, each section is a file, its title in place of the heading.

```
document    ::= [ assets ] [ actors ] [ trust ] { boundary }
boundary    ::= "## " <name> [ exposes ] [ threats ]

assets      ::= "Assets:"      ( named { named } | "- None: " <why> "." )
actors      ::= "Actors:"      named { named }
named       ::= "- " <name> ": " <meaning> "."
trust       ::= "Trust:"       { "- " <actor> ": " <assets> "." }
exposes     ::= "Exposes:"     { "- " <assets> ", for " <actors>
                                 [ ": " <through what> ] "." }
threats     ::= "Threats:"     { "- [" tag "] " <threat> ruling }
ruling      ::= mitigated | accepted | mitigated accepted
mitigated   ::= "- Mitigated: " <how> "." cited { cited }
cited       ::= "- " <path of a statement or a section, not of a threat>
accepted    ::= "- Accepted: " <what the actor still gets> "."
```

## Well-formedness

The conditions on every document are in
[README.md](README.md#well-formedness); here are those of the threat model.

`/specification/unchecked` also lists:

- With the asset `None`, there is no other asset, no actor, no trust and no
  boundary.
- An item of `Exposes:` reads `<assets>, for <actors>`.
- A path under `Mitigated:` is not the one of a definition.

### [security]

- Each asset and each actor is `<name>: <text>`, its name given once.
- An item of `Trust:` starts with an actor of its domain or of those it
  depends on, any at the top level.
- A threat is a tagged item of `Threats:`, in the section of a boundary.
- A section with `Exposes:` is a boundary. One without it names a boundary
  of a domain its own depends on, any at the top level.
- A threat has `Mitigated:`, with a path, `Accepted:`, or both in this
  order.
- A nested path cites a statement or a section, never a threat.

## Semantics

### Assets, actors and boundaries

- An **asset** is what the software protects.
- An **actor** is a position, not a person: a volunteer facing the
  association of others is an attacker like any other.
- `Exposes:` says which assets can be reached across the boundary, by
  which actors, by right or by an attack.
- A new asset, actor, boundary or item of `Trust:` is a decision of the
  human.

### What a ruling promises

- **`Mitigated:` alone:** the actor cannot do it. No sequence of requests
  across the boundary leads there, as long as the statements of its paths
  hold.
- **`Accepted:` alone:** nothing specific stops it, and its text says all
  that the actor gets.
- **Both:** the mitigation reduces it, and `Accepted:` says all that
  remains.

So `Accepted:` is always the whole remaining loss, and an attack that gets
more makes the ruling wrong.

### What trust promises

`Trust:` says which assets an actor is trusted with: `Admin: every asset.`, or
`Manager: the associations they manage.`, by which the managers of one
association trust each other. Whatever an actor does to such an asset is no
threat, even harmful. Trust has no bound, where `Accepted:` has one.

- It gives no right: the operations still say who may run them.
- It is in the actor, not in their means: whoever steals the session of a
  trusted actor is another actor.

### What is assumed

Every ruling assumes this, without saying it:

- the dependencies, the platform and the cryptography do what they claim;
- a negligible chance is none, e.g. guessing 32 random bytes.

A project that doubts one of them writes a threat for it.

### Which threats there are

The pairs of an asset and an actor in `Exposes:` are the list to cover, and
it is finite. The threats are complete when each pair has at least one
threat of its boundary, or is under `Trust:`.

A pair has one threat, whatever the ways to attack. It is split only when
the human could rule otherwise on a part, e.g. accept that an attacker
learns who has an account, and not that they guess a password; or when an
abuse scenario plays a part.

### In several domains

- That of a domain is for the threats on its own assets. It adds to that of
  the top level, and never contradicts it.
- It uses its assets, actors and boundaries, and those of the domains it
  depends on; the top level uses those of any. What several domains share is
  in a domain they depend on.
- A section named as a boundary of such a domain adds to that boundary:
  its own assets there, under `Exposes:`, and their threats.

### Obligations

- [threats] Each threat comes through the boundary of its section, and its
  ruling holds:
  - the words after `Mitigated:` say what its paths state;
  - these paths are enough by themselves to stop it wholly, or `Accepted:`
    states all that remains. What a mitigation relies on beside them is stated
    where it belongs, then cited;
  - a ruling that refers to another holds as that one states it.
- [threat-coverage] Each asset that an operation reachable across a boundary
  reads or changes, with each actor who reaches it there, is a pair of its
  `Exposes:`. Each pair has a threat or trust, and no attack gets more than
  the rulings say. A counterexample is a concrete attack: the requests an
  actor makes, and what they get beyond what is allowed.
- [threat-minimal] No threat can go, or join another, with every pair still
  covered and no ruling lost; without any one of its paths, a mitigation would
  not hold. It is the counterweight of the one above: one adds threats, the
  other removes them.
- [access] Each operation reachable across a boundary says in its cases who
  may run it: ``[owner] When `item.user` is not `session.user`.`` A threat
  mitigated by such cases cites that of each operation that reaches its asset.
- `/specification/placement` also requires: a mitigation is where its behavior
  lives, e.g. a case of `operations.md`, an answer of `api.md`, a `!` rule of
  `technical.md`. One that depends on something running, e.g. a cron job,
  cites `api.md`. A definition mitigates nothing: the guards that call it do.

### What a test establishes

- A threat without `!`: the test of the abuse scenario that plays it covers
  it.
- A threat with `!` has no test. The tests of the statements it cites cover
  its mitigation.

## Advice

A web application where associations share a schedule; an abuse
scenario plays `[guess]`:

```
# Schedule: security

Assets:
- Associations: the schedule and the members of each; who may read and
  change them.
- Accounts: the users' emails, and who signs in as whom.

Actors:
- Attacker: anyone on the internet, with an account or not, facing what
  is not theirs; a former member included.
- Volunteer: a member of an association, facing what its managers do.
- Manager: a member who runs an association.
- Inbox reader: someone with access to a user's inbox.

Trust:
- Manager: the associations they manage.

## Public

Exposes:
- Accounts, for Attacker: the public pages and actions.

Threats:
- [guess] An attacker signs in as another account, by guessing a token
  or a session id.
  - Mitigated: tokens and session ids too long to guess.
    - /common/technical/general/token
- [!enumeration] An attacker who knows an email learns whether it has an
  account.
  - Accepted: Sign in tells it, for any email.
- [!code-guess] An attacker signs in as another account, by trying
  sign-in codes against its email.
  - Mitigated: a code lasts 5 wrong tries, and an email gets at most
    5 codes an hour.
    - /accounts/operations/sign-in-by-code/invalid
    - /accounts/operations/request-sign-in-code/too-many
  - Accepted: 5 codes an hour, 5 tries each, for each email, against
    a million codes.

## Association

Exposes:
- Associations, for Attacker, Volunteer and Manager: the pages and
  actions of an association.

Threats:
- [!other-association] An attacker reads or changes an association.
  - Mitigated: every operation of an association refuses
    non-members.
    - /planning/operations/show-schedule/not-member
    - /planning/operations/take-shift/not-member
    - /planning/operations/add-shift/not-member
    - /accounts/operations/remove-member/not-member
- [!volunteer] A volunteer changes the association as a manager does.
  - Mitigated: the managers' operations refuse volunteers.
    - /planning/operations/add-shift/volunteer
    - /accounts/operations/remove-member/volunteer

## Inbox

Exposes:
- Accounts, for Inbox reader: the sign-in codes.

Threats:
- [!inbox-code] An inbox reader signs in as the user, with a code from
  the inbox.
  - Mitigated: a code lasts 30 minutes and one sign-in.
    - /accounts/operations/request-sign-in-code/sent
    - /accounts/operations/sign-in-by-code/signed-in
  - Accepted: the user's account, by asking for a code while reading
    the inbox.
```
