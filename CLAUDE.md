# Dev43 plugin

Start by reading [process_principles.md](docs/process_principles.md).

This repository is the Dev43 process, packaged as a Claude Code plugin.
The operational rules live in [skills/](skills/).

[process_principles.md](docs/process_principles.md) holds only the context and
the principles. Amend it only for an important topic, such as a new or
changed principle. Never copy skill details into it.

[docs/specification/](docs/specification/README.md) documents the form
of a project's specification: what each document holds and how it is
written. It leads, and the plugin follows it:

- a change of the form changes `docs/specification/` first, and the
  human reviews it;
- then the skills and [check.py](scripts/check.py) follow it. The
  skills state its rules in full, never by a link to it, so that
  they are in the agent's context: the rules every document shares
  in `dev43:core`, the rules of each document in
  `dev43:specification`. They keep its order and its wording.

[docs/future.md](docs/future.md) documents a project's
`docs_future/`, the same way: it leads, and the skills follow it.

[docs_future/](docs_future/) holds the future work on the plugin: the
backlog in [BACKLOG.md](docs_future/BACKLOG.md), and one folder per
future feature.

[tests/](tests/) holds the tests of [scripts/check.py](scripts/check.py):
`python3 -m unittest discover tests`. A change of the script comes
with its tests, and they pass before a commit.

## Working with the human

Each piece of work follows three steps:

1. Exploration: discuss in plain text, one point at a time. No wall of
   text. Require the word `next` to move into production.
2. Production: write the change without interruption, marking in the
   file each choice you are unsure of.
3. Verification: the human reviews the change and rules on the marks.
   Offer to review the marks one by one. Require the word `next` to
   end the verification.

## Commits

- Propose a commit once your changes are complete and coherent.
- Commit only when the human says so and confirms they reviewed the changes.
- Leave pushing to the human.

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

Until 5.0.0, the v5 branch is a beta: `version` is `5.0.0-beta.N`,
and each commit that changes the skills or the scripts raises N, so
that an update of the plugin installs it. A beta has no CHANGELOG
entry and no tag.

Numbering, by the impact on a project following Dev43:

- major: an incompatible change of the documents or the process; the
  project migrates before any work, with `dev43:migrate`.
- minor: a new or improved rule; the project needs some updates to
  follow it, given by a step of `dev43:migrate` when the documents or
  the tests change.
- patch: a fix or clarification of a rule or a script; the project
  works as it is.
