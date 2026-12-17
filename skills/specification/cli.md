# Form: a CLI

The specification of a small to-do CLI, in `docs/`. Match its form and level of detail, not its content.

## `README.md`

````markdown
# Todo: index

Documents:
- [overview.md](overview.md): what the tool is for.
- [technical.md](technical.md): stack and storage.
- [security.md](security.md): nothing to defend.
- [model.md](model.md): what is stored, sets the vocabulary.
- [operations.md](operations.md): what each action does to it.
- [ui.md](ui.md): the commands and their output.
- [scenarios.md](scenarios.md): typical use.
````

## `overview.md`

````markdown
# Todo: overview

Purpose:
- A personal to-do list for the terminal. One user, one machine: add
  a task, see what is left, tick it off.

Non-goals:
- No sync, sharing or accounts.
- No due dates, priorities or tags.
````

## `technical.md`

````markdown
# Todo: technical

Stack:
- Python 3.12, standard library only.
- Installed as a `todo` command.
- Tasks are stored in one JSON file, `~/.todo.json`, created on first
  write.

Test levels:
- Command: the output, the exit code and the file.

Messages:
- Specified: each refusal states its message.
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

## Task

Meaning:
- Something the user has to do.

Fields:
- `text: string`, what to do.
  - [nonempty] Not empty.
- `done: boolean`, whether the user has ticked it off.

## List

Meaning:
- The state: everything the tool stores.

Fields:
- `tasks: list of /model/task`, all the tasks.

Definitions:
- Number of a task: its position in the list, starting at 1.
````

## `operations.md`

````markdown
# Todo: operations

All operations:
- [refused] A refused operation changes nothing and gives a message.

Initial state:
- [empty] The list holds no task.

## Add task

Inputs:
- `text: string`

Cases:
- [stored] Text not empty:
  - a new task with the text, not done, is at the end of the list;
  - returns the new task.
- [empty] Empty text: refused, `Text is empty.`

## List tasks

Cases:
- [result] Always: returns the list.

## Mark done

Inputs:
- `number: integer`

Cases:
- [done] Number of an open task: the task is done; returns it.
- [again] Number of a done task: nothing changes; returns it.
- [missing] Any other number: refused, `No task <number>.`

## Remove task

Inputs:
- `number: integer`

Cases:
- [removed] Number of a task:
  - the task is removed from the list;
  - returns the removed task.
- [missing] Any other number: refused, `No task <number>.`
````

## `ui.md`

````markdown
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
````

## `scenarios.md`

````markdown
# Todo: scenarios

## First day

Start:
- The user has never used the tool.

Steps:
1. They add "buy milk", then "call Ann".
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
