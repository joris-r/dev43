# Form: a CLI

The specification of a small to-do CLI, in `docs/`. Match its form and level of detail, not its content.

## `README.md`

````markdown
# Todo: index

A personal to-do list for the terminal. One user, one machine: add a
task, see what is left, tick it off.

Non-goals:
- No sync, sharing or accounts.
- No due dates, priorities or tags.

Depends on:
- [/common](common/README.md): how the software is built and tested.

Documents:
- [security.md](security.md): nothing to defend.
- [model.md](model.md): what is stored, sets the vocabulary.
- [operations.md](operations.md): what each action does to it.
- [api.md](api.md): the commands and their output.
- [scenarios.md](scenarios.md): typical use.
````

## `common/README.md`

````markdown
# Common: index

Documents:
- [technical.md](technical.md): stack and storage.
````

## `common/technical.md`

````markdown
# Common: technical

Stack:
- Python 3.12, standard library only.
- Installed as a `todo` command.
- Tasks are stored in one JSON file, `~/.todo.json`, created on first
  write.

Test levels:
- Command: unittest, running the `todo` command on a temporary file;
  it observes the output, the exit code and the stored tasks.

Test budget:
- Command: at most 30 s.

Checks:
- Full: `python3 -m unittest`.
````

## `security.md`

````markdown
# Todo: security

Assets:
- None: one local user, who owns the data and the machine.
````

## `model.md`

````markdown
# Todo: model

## State

Everything the tool stores.

Fields:
- `tasks: list of /model/task`, all the tasks.

Definitions:
- [number-of] `number-of(task: /model/task, tasks: list of /model/task): integer`:
  the position of `task` in `tasks`, starting at 1.

## Task

Something the user has to do.

Entity:
- `text: string`, what to do.
- `done: boolean`, whether the user has ticked it off.

Invariants:
- [nonempty] Its `text` is not empty.
````

## `operations.md`

````markdown
# Todo: operations

Initial state:
- [empty] The list holds no task.

## Add task

Inputs:
- `text: string`

Cases:
1. [empty] When `text` is empty.
2. [stored] Otherwise:
   - Effect: a new task `<task>`, with `text`, not done, is at the end
     of the list.
   - Result: `task: /model/task`, `<task>`.

## List tasks

Cases:
1. [empty] When the list holds no task.
2. [listed] Otherwise:
   - Result: `tasks: list of /model/task`, the list.

## Mark done

Inputs:
- `number: integer`

Cases:
1. [missing] When `number` is `number-of(<task>, state.tasks)` for no
   task `<task>`.
2. [again] When `number` is `number-of(<task>, state.tasks)` for a done
   task `<task>`:
   - Result: `task: /model/task`, `<task>`.
3. [done] Otherwise:
   - Effect: the task `<task>` such that `number-of(<task>, state.tasks)`
     is `number` is done.
   - Result: `task: /model/task`, `<task>`.

## Remove task

Inputs:
- `number: integer`

Cases:
1. [missing] When `number` is `number-of(<task>, state.tasks)` for no
   task `<task>`.
2. [removed] Otherwise:
   - Effect: the task `<task>` such that `number-of(<task>, state.tasks)`
     is `number` is removed from the list.
   - Result: `text: string`, the text of `<task>`.
````

## `api.md`

````markdown
# Todo: api

Format:
- One command, `todo`, with a subcommand per call.
- [exit] A line on stderr: exit code 1; otherwise exit code 0.

Invalid:
- [usage] When the subcommand is missing or unknown, or an argument is
  missing or not of its input's type: prints the usage on stderr.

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
- [removed] `Removed <number>: <text>`, `<text>` being `text`.
````

## `scenarios.md`

````markdown
# Todo: scenarios

## First day

Start:
- The list is empty.

Steps:
1. The user adds "buy milk", then "call Ann".
2. They list: both appear, as 1 and 2, not done.
3. They call Ann and run `todo done 2`.
4. They list again: "call Ann" is marked done.

## Cleaning up

Start:
- The list holds 1 "buy milk" (done) and 2 "call Ann".

Steps:
1. The user removes 1.
2. They list: "call Ann" is now task 1.
````
