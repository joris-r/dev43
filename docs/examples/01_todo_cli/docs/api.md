# API

## General

One command, `todo`, with a subcommand per call.

- [exit] A line on stderr: exit code 1; otherwise exit code 0.
- [usage] No subcommand, an unknown one, or an argument missing or not
  of its input's type: prints the usage on stderr; no operation runs.

## Add task

`todo add <text>`, `<text>` the rest of the line, its words joined by
spaces, runs /operations/add-task.

- [empty] On stderr: `Text is empty.`
- [stored] `Added <number>: <text>`, `<number>` the **number** of
  `task`.

## List tasks

`todo list` runs /operations/list-tasks.

- [empty] `Nothing to do.`
- [listed] One line per task of `tasks`, `<number>  [<mark>] <text>`,
  `<number>` its **number**, `<mark>` `x` when done, a space
  otherwise.

## Mark done

`todo done <number>` runs /operations/mark-done.

- [missing] On stderr: `No task <number>.`
- [again] `Done <number>: <text>`, `<text>` the text of `task`.
- [done] `Done <number>: <text>`, `<text>` the text of `task`.

## Remove task

`todo rm <number>` runs /operations/remove-task.

- [missing] On stderr: `No task <number>.`
- [removed] `Removed <number>: <text>`, `<text>` the text of `task`.
