---
description: Close the open patch of a future feature without saving, and restore docs/
allowed-tools: Bash
---

Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py" close` and report
its output, with the command that recovers the discarded edits if it
gives one.
