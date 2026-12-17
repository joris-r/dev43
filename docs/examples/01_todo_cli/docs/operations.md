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
1. [missing] When `number` is the **number** of no task.
2. [again] When `number` is the **number** of a done task:
   - Result: `task: /model/task`, that task.
3. [done] Otherwise:
   - Effect: the task whose **number** is `number` is done.
   - Result: `task: /model/task`, that task.

## Remove task

Inputs:
- `number: integer`

Cases:
1. [missing] When `number` is the **number** of no task.
2. [removed] Otherwise:
   - Effect: the task whose **number** is `number` is removed from the
     list.
   - Result: `task: /model/task`, that task.
