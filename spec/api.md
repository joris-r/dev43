# check.py: api

Format:
- One command, `python3 <path>/check.py`, with a subcommand per call. It runs
  from any folder of the project.
- [name] A feature is given by its name, or by the path of its folder from
  where the command runs.
- [exit] The exit code is 0 when the call does what it is for, 1 when it is
  refused or reports a finding, 2 for a usage error. An opening with changes
  left to resolve, and a save after which a later patch no longer applies, do
  what they are for.
- [streams] What a call does is on stdout, a refusal on stderr.
- The messages say what the answers give; their wording is free.

Invalid:
1. [usage] When the subcommand is missing or unknown, or an argument is
   missing or not of its input's type: the usage, exit code 2.
2. [no-project] When neither the folder of the command nor one above it, up
   to the root of the git repository if any, holds a `.dev43.toml` or a
   `docs/`: says so.
3. [no-git] When the call opens, saves or closes a patch, and the project is
   in no git repository: says so.

## Open patch

Call:
- `open <name> [<number>]`

Runs:
- /operations/open-patch

Answers:
- [already-open] The name of the feature of `open`, and that its patch is to be saved or
  closed first; only closed, when its stage is not `editing`.
- [unknown] That no feature has this name.
- [staged] That changes of the specification are staged, and are to be
  committed or unstaged first.
- [unresolved] The paths of `files`, and that they are to be resolved first.
- [blocked] The path of `patch`, and that it is to be opened first.
- [ignored] The paths of `files`, that git ignores them, and that they are to
  be moved first.
- [opened] The path of the patch, whether it is new, whether changes are left
  to resolve, and the commands that end the edition.

## Save patch

Call:
- `save`

Runs:
- /operations/save-patch

Answers:
- [none-open] That no patch is open.
- [stopped] That an earlier command stopped before its end, and that the patch
  is to be closed.
- [gone] The name of the feature, that it no longer exists, and that the patch
  is to be closed.
- [unresolved] The paths of `files`, and that they are to be resolved first.
- [saved] The path of the patch, and that it is removed when `empty`; the
  path of each patch of `emptied`, and that it is removed; the path of
  `clashing`, if any, and that it no longer applies.

## Close patch

Call:
- `close`

Runs:
- /operations/close-patch

Answers:
- [none-open] That no patch is open.
- [closed] The path of the patch; when there is `discarded`, a git command
  that, run once the patch is opened again, puts the files of `discarded`
  back in the specification folder.
