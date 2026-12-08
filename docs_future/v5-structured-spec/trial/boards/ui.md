# UI

## Boards screen

At `/`.

Shows, top to bottom:
1. [header] /accounts/ui/header-bar.
2. [banner] /ui/banner.
3. [heading] The heading "Boards".
4. [boards] The boards of /boards/operations/list-boards, each an Item.
5. [add] An icon button labelled "Add board".

- [load-failed] Its first load failed other than with 401: /ui/banner
  reads "The boards could not be loaded."

Actions:
- [open] A click on the title of a board: goes to its Board screen.
- [add-board] "Add board": runs /boards/operations/add-board.

## Board screen

At `/boards/<id>`.

Shows, in order:
1. [header] /accounts/ui/header-bar.
2. [banner] /ui/banner.
3. [board] The board, an Item.
4. [columns] Its columns in order, left to right, each an Item (layout
   not testable), each holding:
   1. its cards in order, top to bottom, each an Item;
   2. [add-card-button] an icon button labelled "Add card".
5. [add] An icon button labelled "Add column".

- [load-failed] Its first load failed other than with 401:
  - only /accounts/ui/header-bar shows;
  - /ui/banner reads "The board could not be loaded."

Actions:
- [add-column] "Add column": runs /boards/operations/add-column.
- [add-card] "Add card": runs /boards/operations/add-card in its
  column.

## Item

A board, column or card on a screen.

Shows, in order:
1. [title] Its title; an empty title reads "(Untitled)".
2. [actions] An icon button labelled "Actions".

- [article] It is an element with the ARIA role `article`, named by its
  title as shown.

Actions:
- [open-menu] "Actions": opens the Actions menu.
- [edit] On the Board screen, a click on its title: opens the Title
  input, holding that title.
- [created] Once an item is added, by any of:
  - /boards/operations/add-board;
  - /boards/operations/add-column;
  - /boards/operations/add-card;

  its Item is shown, its title as the Title input, empty.

## Actions menu

### On a column

Shows, in order:
1. [left] "Move left", unless the column is first.
2. [right] "Move right", unless it is last.
3. [column-delete] "Delete".

### On a card

Shows, in order:
1. [up] "Move up", unless the card is first in its column.
2. [down] "Move down", unless it is last.
3. [to-column] "Move to column".
4. [card-delete] "Delete".

### On a board

Shows:
- [board] "Delete".

### Actions

Actions:
- [left-right] "Move left" or "Move right": runs
  /boards/operations/move-column, swapping the column with its
  neighbour on that side.
- [up-down] "Move up" or "Move down": runs /boards/operations/move-card,
  swapping the card with its neighbour on that side, in its column.
- [move-to] "Move to column": opens the Move dialog.
- [delete] "Delete": runs /boards/operations/delete, the first that
  holds:
  1. a board or column holding a column or card: after the Delete
     dialog;
  2. an empty board or column, or a card: at once.
- [delete-load] On the Boards screen, "Delete" first runs
  /boards/operations/show-board on the board, to know its columns; that
  failing is a failed change, as /boards/ui/changes/failed.
- [gone] A deleted Item is no longer shown.
- [board-shown] Deleting the board of the Board screen: goes to the
  Boards screen.
- [focus] After a move from this menu or the Move dialog, the focus is
  on, the first that holds:
  1. [focus-same] for a column, or a card moved within its column: its
     "Actions" button;
  2. [focus-other] for a card moved to another column:
     the first that holds, in its former column:
     1. the "Actions" button of the card now at its former position;
     2. that of the previous card, if it was last;
     3. the "Add card" button, if the column is left empty.

## Delete dialog

A modal dialog (modal not testable).

Shows, in order:
1. [question] The question:
   - for a board: "Delete this board, its columns and their cards?";
   - for a column: "Delete this column and its cards?".
2. [buttons] A "Delete" and a "Cancel" button.

Actions:
- [delete] "Delete": deletes.
- [cancel] "Cancel", or Escape: closes the dialog; nothing is deleted.
- [only] Nothing but "Delete" deletes.

## Move dialog

A modal dialog named "Move card", for a card.

Shows, top to bottom:
1. [rows] Every column of the card's board, in order, each a row
   holding:
   1. its title `<column>`;
   2. [current] "(current)", for the card's column;
   3. a "Top" button, named "Move to top of <column>";
   4. a "Bottom" button, named "Move to bottom of <column>".
2. [cancel] A "Cancel" button.

- [aligned] The buttons of all rows are aligned, whatever the length of
  the titles (layout not testable).

Actions:
- [top] "Top": runs /boards/operations/move-card to position 1 in that
  column, and closes the dialog.
- [bottom] "Bottom": runs it to last in that column, and closes the
  dialog.
- [close] "Cancel", or Escape: closes the dialog; the card is not
  moved.

## Drag and drop

Actions, on the Board screen:
- [onto] Dragged onto another of its kind, to that element's position:
  - a column: runs /boards/operations/move-column;
  - a card: runs /boards/operations/move-card.
- [column-end] A card dragged onto a column, outside its cards: runs
  /boards/operations/move-card, last in that column.
- [itself] A column or card dropped onto itself: nothing runs.

## Title input

A focused text input, in place of an Item's title, taking at most 100
characters.

Actions:
- [record] Enter, or focus leaving the input:
  - runs /boards/operations/rename with its text, even empty;
  - the input is replaced by the title.
- [escape] Escape:
  - the input is replaced by the title before editing;
  - no request is sent.

## Changes

- [shown] A change is shown:
  - a rename, move or delete: at once, before the API answers;
  - a creation: once it has answered.
- [failed] The request of a change, a creation included, failed other
  than with 401:
  - the screen then shown reloads its data from the API;
  - /ui/banner reads "The change could not be saved; the screen was
    reloaded."
