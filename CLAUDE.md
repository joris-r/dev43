# Dev43 plugin

Start by reading [docs/README.md](docs/README.md), then only the folder
that the work touches.

This repository is the Dev43 process itself, packaged as a Claude Code plugin.
The operational rules live in [skills/](skills/).

[docs/README.md](docs/README.md) holds only the goal, the two rules, the
rationale and the principles. Amend it only for an important topic. Never copy
into it the details of another document or of a skill.

[docs/](docs/) is the documentation, for a human, in two independent
parts: the process ([docs/process/](docs/process/)) and the
specification language ([docs/specification/](docs/specification/)).
[skills/](skills/) are not documentation: they are instructions for
the agents, organised by what an agent needs. A change of a rule is
decided in the documentation first, then carried to the skills, in the
same work or later, as the human chooses.

The form of a project's specification is described in three places, each
for its reader:

- [docs/specification/](docs/specification/README.md): the full
  description, in a general tone, for a human. A change of the form is
  decided here first, then carried to the two others.
- [skills/core/](skills/core/SKILL.md), "How to read specification":
  what an agent needs to read a specification, loaded in every session.
- [skills/specification/](skills/specification/SKILL.md): what an agent
  needs to write one: the logic, the form, the constraints and the
  advice of each document.

[docs_future/](docs_future/) holds the future work on the plugin: the
backlog in [BACKLOG.md](docs_future/BACKLOG.md), and one folder per
future feature.

[tests/](tests/) holds the tests of [scripts/check.py](scripts/check.py):
`python3 tests/run.py`, which runs them in parallel. A change of the
script comes with its tests, and they pass before a commit.

## Reasoning

This is a computer science project, so its notions are mathematical.
Ground every definition and every argument:

- define a notion only with notions already defined, down to ones taken
  as given, and say which are;
- a recursive definition has a base case;
- an argument starts from what is established, never from its own
  conclusion.

Before proposing a definition, name the notions it uses and check that
none of them depends on it.

## Writing

The human reads the Markdown in source mode, where a table is hard to
read: write a list, nested if needed, instead of a table.

The documents of [docs/](docs/) are read in one order, that of the indexes:
`docs/README.md`, then `process/`, then `specification/`. A link goes only
forward, to a later document or further down the same one, as a shortcut.
What was already read is named in plain words, without a link. The
examples, which are specifications, keep the links of their form.

## Working with the human

Each piece of work follows three steps:

1. Exploration: discuss in plain text, one point at a time. No wall of
   text. Require the word `next` to move into production.
2. Production: write the change without interruption, marking in the
   file each choice you are unsure of.
3. Verification: the human reviews the change and rules on the marks;
   offer to go through them one by one. The word `next` ends it and
   approves the commit. Leave pushing to the human.

## Splitting the work

The documents are long: reading the whole repository takes about 200k
tokens, and each request sends again all that was read. When possible:

- During Exploration, propose to split a large change into passes, one
  session and one commit each, by what each must read, e.g.:
  1. `docs/specification/` and the examples;
  2. `scripts/check.py` with its tests;
  3. the skills and the step of `dev43:migrate`.
- End a pass by writing what the next one needs in the README of the
  feature, under `Next`, so that it starts after a `/clear`.
- Find the place with `grep`, then read only that section, above all in
  `scripts/check.py` and `tests/test_check.py`. Print only the end of a
  long output.

## Releases

Release only when the human asks. A release:

- sets `version` in [plugin.json](.claude-plugin/plugin.json);
- adds the version to [CHANGELOG.md](CHANGELOG.md), with its date and
  its main changes in one or two lines, then one sub-item per other
  change of a rule, a script or a migration step, so that a project
  sees every change of its process; a new minor version also gets its
  subsection, a new major version its section and its impact;
- is the commit `vX.Y.Z: <summary>`, its body listing the changes,
  tagged `vX.Y.Z`.

Numbering, by the impact on a project following Dev43:

- major: an incompatible change of the documents or the process; the
  project migrates before any work, with `dev43:migrate`.
- minor: a new or improved rule; the project needs some updates to
  follow it, given by a step of `dev43:migrate` when the documents or
  the tests change.
- patch: a fix or clarification of a rule or a script; the project
  works as it is.

## Dev43 on check.py

Work on `scripts/check.py`, `tests/`, `spec/` and `spec_future/` follows
the Dev43 process. Before any such work, load the `dev43:core` skill and
follow it; it replaces "Working with the human" and "Splitting the work".
Its specification is in `spec/`, its future features in `spec_future/`.

All other work, e.g. on `skills/`, `docs/` and `docs_future/`, is done
without Dev43. `docs/` is the documentation of the plugin, not the
specification of `check.py`.

If the `dev43:core` skill is missing, ask the human to install the Dev43
plugin from https://github.com/joris-r/dev43
(marketplace `joris-r/dev43`, plugin `dev43@dev43`).
