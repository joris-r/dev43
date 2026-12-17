# Kanban: UI

Statements:
- [current] The page shows the board as stored: it runs
  /operations/show-board when opened, and follows each operation it
  runs.

## Board page

Route:
- `/`

Mockup:
- `_design/board-page.html`

Reads:
- /operations/show-board

Shows:
1. [banner] The Error banner.
2. [columns] The three Columns, side by side, in column order.

## Error banner

Mockup:
- `_design/error-banner.html`

Shows:
- [hidden] Page opened, or an operation succeeds: hidden.
- [message] An operation is refused: its message.
- [unreachable] An operation gets no answer: `Server unreachable.`

## Column

Mockup:
- `_design/column.html`

Shows:
1. [name] Its name: "To do" for `todo`, "Doing" for `doing`, "Done"
   for `done`.
2. [add] The Add form, in To do only.
3. [cards] Its Cards, in board order.

## Add form

Mockup:
- `_design/add-form.html`

Shows:
- [field] A text field, empty when the page opens, with the
  placeholder `New card`.

Actions:
- [add] Enter, or focus leaving the field, with text in it: runs
  /operations/add-card with the text as title.
  - [emptied] Accepted: the field is empty.
- [cancel] Esc in the field: the field is empty; nothing runs.

## Card

Mockup:
- `_design/card.html`

Shows:
1. [title] Its title.
2. [delete] A "×" button.

Actions:
- [delete-click] "×" clicked: runs /operations/delete-card with its
  id, without confirmation.
- [pad] Clicked elsewhere: opens the Move pad on it.

## Move pad

Mockup:
- `_design/move-pad.html`

Shows:
- [closed] Page opened: hidden.
- [open] Opened on a card, also when open on another: next to that
  card, four arrows in a cross, "↑" above, "↓" below, "←" left, "→"
  right; an arrow is disabled when its move would be refused.
- [dismissed] An arrow clicked, Esc, its card deleted, or a click
  outside the pad and the cards: hidden.

Actions:
- [move] An arrow clicked: runs /operations/move-card with the card's
  id and the arrow's direction: `up` for "↑", `down` for "↓", `left`
  for "←", `right` for "→".
