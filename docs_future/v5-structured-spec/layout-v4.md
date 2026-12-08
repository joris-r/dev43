# Document structure, v4

What the skills say today (v4.13). The authority is
[the specification skill](../../skills/specification/SKILL.md).

## The documents

In `docs/`, each only when needed, `security.md` always.

| Document | Holds | Tags |
|---|---|---|
| `README.md` | index of the documents | no |
| `overview.md` | purpose, non-goals | no |
| `technical.md` | stack, conventions, test policy | only `!` |
| `security.md` | threat model | threats |
| `model.md` | all the data and its invariants | invariants |
| `operations.md` | every read and change of the state, with its API binding | cases, rules |
| `ui.md` | what the user meets, commands included | displays, actions |
| `contents.md` | authored texts | no |
| `design.md`, `_design/` | look rules, mockups | no |
| `scenarios.md` or `_scenarios/` | end-to-end tests the human controls | by section |

## Shared by all documents

- One `##` section per concept, operation, element or scenario; a
  concept or operation has the same name across documents.
- A domain is a folder holding its own documents; its `README.md`
  says `Depends on: /tasks, /users.`
- Nested lists, never tables.
- A tag starts a line, unique in its section: `- [empty] …`. A `!`
  tag marks what no test cites.
- A path is `/<domain>/<file>/<section>/<tag>`.

## model.md

```
## <Concept>

<Meaning.>

- `<field>: <type>`, <meaning>.
  - [<tag>] <Invariant.>

<Definition of a derived name, untagged.>
```

- One concept is the state: everything stored.

## operations.md

```
## General

- [<tag>] <Statement applying to every operation.>
- [<tag>] <Rule shared by some operations.>

## Initial state

- [<tag>] <State before the first operation.>

## <Operation>

<Purpose, only if unclear.>

HTTP: `<method> <route>` with `<body>`.
Trigger: <when, if nothing in ui.md runs it>.
Extends <path of another domain's operation>.

Inputs:
- `<name>: <type>`

Cases:
1. [<tag>] /operations/general/<tag> applies.
2. [<tag>] <Condition>: <state after, result, status, message>.

Then:
- [<tag>] After <cases>: <statement>.
```

- Cases bulleted: exactly one applies. Numbered: the first that
  holds.
- Access is a tagged case, or a rule of `## General`.

## ui.md

```
## <Element: page, component, command>

<Binding: At `/…`, or Command: `…`.>

Shows:
- [<tag>] <What, in order; one case per state or outcome.>

Actions:
- [<tag>] <Trigger>: runs <operation> with <inputs>.
  - [<tag>] <Display of one outcome.>
```

## security.md

```
## Assets
## Actors
## Boundaries
## Threats

### <Boundary>

- [<tag>] <Threat on an asset.>
  - Mitigated: <how>.
    - <path of the mitigating statement>
  - Accepted: <what the attacker still gets>.
```

## contents.md

```
## <Text>

<Goal, then structure in reading order. Backticked text is exact.>
```

## Scenarios

```
## <Scenario>

<Starting state.>

- <A trigger of ui.md, or what the user then sees.>
```

## docs_future

```
docs_future/
  BACKLOG.md            the project backlog
  <feature>/
    BACKLOG.md          description, ## Outline, ## Lessons, ## For the human
    <n>.patch           git patch of docs/ for increment n
```
