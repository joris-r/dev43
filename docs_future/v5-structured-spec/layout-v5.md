# Document structure, v5 as envisioned

A draft, compared with [layout-v4.md](layout-v4.md). The candidates
(A to K) are in [README.md](README.md).

**Open** marks what is not decided. The skeletons of the interface
documents are first proposals.

## The principle

- `model.md` defines the state.
- `operations.md` defines the allowed transitions and reads of that
  state.
- The interface documents define how information and actions flow
  between the software and the outside:
  - `ui.md`: a person acts on a display;
  - `api.md`: something calls the software: another software, a
    command line, a cron job, a migration, an event waking it;
  - `outbound.md`: the software calls something: email, a third-party
    API, files.
- Interfaces cite operations, never the reverse.
- Safety and liveness: `model.md` and `operations.md` define what
  is safe, the interfaces make it happen. An operation nothing runs is
  allowed.

## The documents

| Document | Holds | Change from v4 |
|---|---|---|
| `model.md` | data, invariants, types, definitions | A, B |
| `operations.md` | who may, what changes, what is returned | bindings leave; H, I |
| `ui.md` | the displays and their actions | no commands; E, G, J |
| `api.md` | calls into the software, commands | new, replaces `Trigger:` |
| `outbound.md` | calls the software makes | new |
| `performance.md` | performance, non-functional like security | new, optional |

`README.md`, `overview.md`, `technical.md`, `security.md`,
`contents.md`, `design.md`, `_design/` and `docs_future/` stay as in
v4.

An interface document gives the form (routes, bodies, commands) only
as far as the human cares.

## Shared layout

As in v4, plus:

- One clause per line: a condition, then its outcome (C).
- Compound conditions: "any of:", "all of:", "the first that
  holds:" (C).
- Numbered list: order matters. Bulleted: it does not (G).
- `<word>` names a value spoken of more than once (D).
- `###` groups inside a section, outside paths (F).

## model.md

```
## <Type or concept>

<Meaning.>

- `<field>: <type>`, <meaning>.
  - [<tag>] <Invariant.>
- [input] Given as input: <what is accepted>, stored as <form>.

Definitions:
- [<tag>] <Name>: <rule>.
```

- A value not of an input's type is refused, by Dev43 (A).
- An input typed as an entity is given by its id; an id naming
  nothing is refused by a case (A).

## operations.md

```
## <Operation>

<Purpose, only if unclear.>

Abstract. | Extends <operation>. | Public.

Inputs:
- `<name>: <type>`

Definitions:
- [<tag>] <A value the cases compute.>

Cases:
1. [<tag>] <Condition>: <state after, what is returned>.
2. [open] Otherwise: as the operation extending it says.   (abstract)

Then:
- [<tag>] After <cases>: <statement>.
```

- A refusal is known by its case name: status and message belong to
  the interfaces.
- Access is a chain of abstract operations, e.g. Signed-in request,
  then Item request (I). A case is inherited along the chain (H).

## ui.md

```
## General

- [<tag>] <Display of an abstract refusal, once (J).>

## <Page or component>

At `<route of the page>`.

Shows, top to bottom:
1. [<tag>] <Content.>

- [<tag>] <Rule on those contents.>

Actions:
- [<tag>] <Trigger>: runs <operation> with <inputs>, by its case:
  - [<tag>:<case>] <Display.>
```

## api.md

```
## General

- [<tag>] <Format of bodies, how the caller is identified.>
- [<tag>:<case>] <Answer to an abstract refusal, once.>
- [<tag>] <Request that reaches no operation, e.g. not JSON.>

## <Operation>

`<method> <route>` with `<body>`, or `<command> <arguments>`.
Runs <operation>.

- [<tag>:<case>] <Status and body, or output and exit code.>
```

Log out, split:

```
operations.md                     api.md

## Log out                        ## Log out

Extends …/signed-in-request.      `POST /api/logout`, runs …/log-out.

Cases:                            - [ended:ended] 204, clearing the
- [ended] The session is            cookie `session`.
  deleted.
```

A call by the system, in `api.md`:

```
## <Operation>

<The cron job or event, and when>. Runs <operation>.
```

## outbound.md

```
## <What is sent or fetched>

For <case of an operation>.

- [<tag>] <Channel, recipient, format.>
- [<tag>] <Its failure.>
```

- The case says what is sent; `outbound.md` says how, and cites the
  text of `contents.md`.

## Scenarios

```
## <Scenario>

<Starting state.>

- <An action through an interface, or what the actor then gets back.>
```

- In plain words; an exact value only when it is the point of the
  step.

## Test coverage

It follows the test levels of `technical.md`:

- black box: it starts from the interface documents, reaching the
  operations they run;
- unit, inside the software: it covers the operations themselves.

By exception, a case no test level can reach is tagged `!` and checked
in review.

## performance.md

Optional. **Open**: its layout; a first proposal, after `security.md`:

```
## Sizes

- <Expected volume or load.>

## Points

- [<tag>] <What could be slow at those sizes.>
  - Met: <how>.
  - Accepted: <what gets slow, and when>.
```

## Open points

From the split:

- Taking time into account, a topic of its own.
- Liveness, a topic of its own: what must happen.
- The order between interface refusals and operation refusals, e.g.
  bad JSON before the session, bad fields after it.

From the [trial](trial/README.md), written before the split:

- H: a test path per operation for each inherited case; 25 on
  Minikan after the split, against 5 in v4.
- H: how an extension narrows an inherited input.
- E: no keyword for no answer; the tag often repeats the case.
- G: separating contents and rules adds tags.
