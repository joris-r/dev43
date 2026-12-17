# Todo: UI

Statements:
- One command, `todo`, with a subcommand per operation.
- [errors] Operation refused: its message on stderr, exit code 1.
- [success] Operation succeeded: exit code 0.
- [usage] No subcommand, an unknown one, or an argument missing or not
  of its input's type: prints the usage, exit code 1.

## Add task

Command:
- `todo add <text>`

Shows:
- [added] Accepted: `Added <number>: <text>`

Actions:
- [run] Runs /operations/add-task; the text is the rest of the line,
  words joined by spaces.

## List tasks

Command:
- `todo list`

Shows:
- [lines] Some tasks: one line per task, `<number>  [<mark>] <text>`,
  the mark `x` when done, a space otherwise.
- [empty] No task: `Nothing to do.`

Actions:
- [run] Runs /operations/list-tasks.

## Mark done

Command:
- `todo done <number>`

Shows:
- [done] Accepted: `Done <number>: <text>`, also when it was already
  done.

Actions:
- [run] Runs /operations/mark-done.

## Remove task

Command:
- `todo rm <number>`

Shows:
- [removed] Accepted: `Removed <number>: <text>`

Actions:
- [run] Runs /operations/remove-task.
