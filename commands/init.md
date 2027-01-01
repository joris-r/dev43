---
description: Set up Dev43 in the current project (CLAUDE.md, the specification and future folders)
allowed-tools: Bash, Read, Write, Edit, Skill
---

Set up the Dev43 process in the current project. Templates are in
`${CLAUDE_PLUGIN_ROOT}/templates/`.

1. If a commit records the Dev43 state
   (`git log -1 --grep='^Dev43-Next: '`), stop: Dev43 is already set
   up. Show the current state and do nothing else.
2. Look for source code in the project, and tell the human whether you
   found any: it sets the mode (steps 6 and 7).
3. If the project is not a git repository, run `git init`; the
   permission prompt is the human's approval, do not ask separately.
   Dev43 relies on git; do not go on without it.
4. `CLAUDE.md`:
   - absent → copy the template;
   - present → append the template's lines, unchanged, after showing
     them to the human. The Dev43 rules stay in the `dev43:core` skill,
     never in `CLAUDE.md`.
5. Ask the human the name of the software, and where the specification
   and the future features go:
   `docs/` and `docs_future/` at the project root by default, or other
   folders below it (e.g. when `docs/` already holds documents the
   process does not own). For other folders, write `.dev43.toml` at
   the project root, with the paths relative to it:
   `specification = "<path>"` and `future = "<path>"`. Below, `docs/`
   and `docs_future/` name the chosen folders.
   Create `docs/security.md` holding only the title
   `# <software>: security`, `docs/common/technical.md` holding only the
   title `# Common: technical`, `docs/common/README.md`:

   ```
   # Common: index

   Documents:
   - [technical.md](technical.md): how the software is built and tested.
   ```

   and `docs_future/BACKLOG.md` holding only the title `# Backlog`, with
   source code the entry `- Write the threat model.` under it.
6. Stage and commit only the files you created or changed, as
   `[init] Dev43 setup`, so that later phases can diff against it. End
   the message with the state trailers (see `dev43:core`, State):
   `Dev43:` the `version` in
   `${CLAUDE_PLUGIN_ROOT}/.claude-plugin/plugin.json`,
   `Dev43-Specification:` `complete` without source code, `partial`
   with it, and `Dev43-Next: Pause`.
7. List what you created, then load `dev43:planning` and propose the
   plan of the first increment, which frames the project (see
   `dev43:specification`, `framing.md`): typical plan `full` without source
   code, `specify-existing` with it, and every gate (see `dev43:core`,
   Gates).
