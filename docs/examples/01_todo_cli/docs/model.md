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
