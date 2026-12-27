# Kanban: ui

Part:
- /common/technical/page

## Page Board

Route:
- `/`

View:
1. [banner] Error banner; initially hidden.
2. [columns] The three columns, side by side, in the order of
   `column-order()`.
   1. [name] Its name: "To do" for `todo`, "Doing" for `doing`,
      "Done" for `done`.
   2. [title] In To do only: a text field, with the placeholder
      `New card`; initially empty.
   3. [cards] Its cards in the last ./show/result, by position.
      1. [card] A card: its title.
         1. [delete] Button "×".
3. [pad] Move pad, next to the card it is open on; initially hidden.
   1. [direction] Four arrows in a cross, a choice of a direction:
      "↑" for `up` above, "↓" for `down` below, "←" for `left` on
      the left, "→" for `right` on the right.
   2. [close] Button "Close".

Rules:
- [edge] An arrow is disabled when its move would be the case
  /operations/move-card/edge.

### show

On:
- arrival
- /operations/add-card: accepted
- /operations/delete-card: missing, removed
- /operations/move-card: missing, up, down, left, right

Does:
- runs /operations/show-board

Outcomes:
- [result]
  - ./cards show its cards

No answer:
- [unreachable]
  - ./banner shows "Server unreachable."

### title-change

On:
- change of ./title

Does:
- runs /operations/add-card

Outcomes:
- [empty]
  - ./banner shows "Title is empty."
- [accepted]
  - ./title empty
  - ./banner hidden

No answer:
- [unreachable]
  - ./banner shows "Server unreachable."

### title-escape

On:
- escape on ./title

Does:
- ./title empty

### card-click

On:
- click on a ./card

Does:
- ./pad shown, open on the card, also when open on another

### delete-click

On:
- click on a ./delete

Does:
- runs /operations/delete-card with `card` from the card of
  ./delete

Outcomes:
- [missing]
  - ./banner shows "This card no longer exists."
- [removed]
  - ./banner hidden
  - ./pad hidden, if open on that card

No answer:
- [unreachable]
  - ./banner shows "Server unreachable."

### direction-change

On:
- change of ./direction

Does:
- runs /operations/move-card with `card` from the card ./pad is
  open on

Outcomes:
- [missing]
  - ./banner shows "This card no longer exists."
  - ./pad hidden
- [up], [down], [left], [right]
  - ./banner hidden
  - ./pad hidden
- [edge]
  - ./banner shows "Cannot move there."

No answer:
- [unreachable]
  - ./banner shows "Server unreachable."

### close-click

On:
- click on ./close

Does:
- ./pad hidden

### pad-escape

On:
- escape on ./pad

Does:
- ./pad hidden
