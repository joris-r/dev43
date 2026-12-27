# security.md

The threat model: what the software protects, from whom, and where
trust changes; then each threat, mitigated by statements of behavior
or accepted by the human.

It is closed: an actor gets from an asset what the operations are meant
to give them, and what `Accepted:` says. Anything more is a defect: a
threat is missing, or a mitigation does not hold.

The [grammar](#grammar) gives the form, the [semantics](#semantics) what
each ruling promises and which threats there are.

## Skeleton

```
# <domain>: security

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

## Sections

- The anonymous section holds `Assets:`, `Actors:` and `Trust:`, in
  this order, untagged.
- Then one section per boundary, a place where someone the software does
  not control reaches it, named after it: `Exposes:`, then `Threats:`,
  when it has some.

## Assets, actors and trust

- Each asset and each actor has a name, which `Trust:`, `Exposes:` and
  the threats use, in the form their sentence needs.
- An actor is a position, not a person: a volunteer facing the
  association of others is an attacker like any other.
- `Trust:` says which assets an actor is trusted with: `Admin: every
  asset.`, or `Manager: the associations they manage.`, by which the
  managers of one association trust each other.
- A new asset, actor, boundary or item of `Trust:` is a decision of the
  human. In a supervised run, the orchestrator rules on the first three
  and logs them; trust waits for the human, and the pair has a threat
  until then.

## Boundaries

- `Exposes:` says which assets can be reached across the boundary, by
  which actors, by right or by an attack. Each item pairs each of its
  assets with each of its actors.
- After the colon, it may say through what: the pages, a file, an email.

## Threats

- A threat is one tagged item, which says what an actor does to an asset,
  then its ruling in nested items:
  - `Mitigated: <how, in a few words>.`, then one nested item per
    path of a statement that mitigates it, or of a section, which
    stands for every statement under it;
  - `Accepted: <what the actor still gets, and its bound>.`
- It has one of them, or both, in this order.
- It may cover several actors or several assets.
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

## Grammar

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
mitigated   ::= "- Mitigated: " <how> "." { "- " path }
accepted    ::= "- Accepted: " <what the actor still gets> "."
path        ::= <path of a statement or a section, not of a threat>
```

- `None` is the only asset, without actors, trust nor boundaries: there is
  nothing to defend.
- `mitigated` has one path or more.
- A boundary has `exposes`, except one that only adds threats to the
  boundary of [another domain](#where-it-lives).

## Semantics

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

Whatever an actor does to an asset they are trusted with is no threat,
even harmful. Trust has no bound, where `Accepted:` has one.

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

### Obligations

- **Exposure:** each asset an operation reachable across a boundary reads
  or changes, for an actor who reaches it there, is a pair of its
  `Exposes:`.
- **Coverage:** each pair has a threat or trust, and no attack gets more
  than the rulings say. A counterexample is a concrete attack: the
  requests an actor makes, and what they get beyond what is allowed.
- **Sufficiency:** the paths of a mitigation are enough by themselves. What
  it relies on beside them is stated where it belongs, then cited.
- **Necessity:** without any one of its paths, the mitigation would not
  hold; and no threat can go, or join another, with every pair still
  covered and no ruling lost.

The last one is the counterweight of the second: one adds threats, the
other removes them.

## Where it lives

- The top level always has one `security.md`. With nothing to
  defend, its `Assets:` has one item, `None: <why>.` Empty, it is not
  written yet.
- A domain may have its own, for the threats on its own assets. Each
  of its clauses and sections is optional.
- It adds to the top-level one and never contradicts it.
- It uses the assets, the actors and the boundaries of its own
  `security.md` and of those of the domains it depends on; the top level,
  of any. What several domains share goes in a domain they depend on.
- A section named as a boundary of such a domain adds to that boundary:
  its own assets there, under `Exposes:`, and their threats.
- A domain's threat cites the statements of its domain and of the
  domains it depends on.

## Coverage by tests

- The path of a threat is `/security/<boundary>/<tag>`.
- A threat is covered by the test of an abuse scenario that plays
  it: its `Plays:` cites the threat's path, e.g.
  `/security/public/guess`.
- A threat no scenario plays is tagged `!`: `[!enumeration]`. Its
  mitigation is covered by the tests of the statements it cites.
