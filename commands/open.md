---
description: Open a patch of a future feature in docs/, to read or edit it (/dev43:open <feature> [<n>])
argument-hint: <feature> [<n>]
allowed-tools: Bash
---

Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py" open $ARGUMENTS`
and report its output.

On success, tell the human in two lines: `docs/` now holds the feature
up to that patch, `git diff -- docs` shows it, edits to `docs/` go into
the patch with `/dev43:save`, and `/dev43:close` discards them. Nothing
is staged or committed while it is open.
