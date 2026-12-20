# Todo: api

Statements:
- One command, `todo`, with a subcommand per call.
- [exit] A line on stderr: exit code 1; otherwise exit code 0.
- [usage] No subcommand, an unknown one, or an argument missing or not
  of its input's type: prints the usage on stderr; no operation runs.

## Add task

Call:
- `todo add <text>`, `<text>` the rest of the line, its words joined
  by spaces

Runs:
- /operations/add-task

Answers:
- [empty] On stderr: `Text is empty.`
- [stored] `Added <number>: <text>`, `<number>` being
  `number-of(task, state.tasks)`.

## List tasks

Call:
- `todo list`

Runs:
- /operations/list-tasks

Answers:
- [empty] `Nothing to do.`
- [listed] One line per task `<task>` of `tasks`,
  `<number>  [<mark>] <text>`, `<number>` being
  `number-of(<task>, state.tasks)`, `<mark>` `x` when done, a space
  otherwise.

## Mark done

Call:
- `todo done <number>`

Runs:
- /operations/mark-done

Answers:
- [missing] On stderr: `No task <number>.`
- [again] `Done <number>: <text>`, `<text>` the text of `task`.
- [done] `Done <number>: <text>`, `<text>` the text of `task`.

## Remove task

Call:
- `todo rm <number>`

Runs:
- /operations/remove-task

Answers:
- [missing] On stderr: `No task <number>.`
- [removed] `Removed <number>: <text>`, `<text>` the text of `task`.
