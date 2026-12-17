# Todo: model

## State

Meaning:
- Everything the tool stores.

Fields:
- `tasks: list of /model/task`, all the tasks.

Definitions:
- [number] The **number** of a task: its position in `tasks`, starting
  at 1.

## Task

Meaning:
- Something the user has to do.

Entity:
- `text: string`, what to do.
- `done: boolean`, whether the user has ticked it off.

Invariants:
- [nonempty] Its `text` is not empty.
