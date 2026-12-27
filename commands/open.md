---
description: Open a patch of a future feature in docs/, to read or edit it (/dev43:open <feature> [<n>])
argument-hint: <feature> [<n>]
allowed-tools: Bash
---

Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py" open $ARGUMENTS`
and report its output.

On success, tell the human in a few lines: `docs/` now holds the feature
up to that patch; `git diff -- docs` shows that patch and the edits, and
`git diff --cached -- docs` the patches before it, which are staged;
`/dev43:save` writes the edits into the patch, `/dev43:close` discards
them, and both unstage `docs/`. Nothing is committed while it is open.
