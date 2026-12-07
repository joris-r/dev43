---
description: Save the open patch of a future feature and restore docs/
allowed-tools: Bash
---

Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py" save` and report
its output. If it names files to resolve, or a later patch that no
longer applies, list them and stop.
