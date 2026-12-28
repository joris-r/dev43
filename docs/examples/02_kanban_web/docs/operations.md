# Kanban: operations

Part:
- /common/technical/server

Initial state:
- [empty] The board holds no card.

## Show board

Cases:
- [result] Result: `cards: list of /model/card`,
  `board-order(state.cards)`.

## Add card

Inputs:
- `title: string`

Cases:
1. [empty] When `title` is empty once trimmed.
2. [accepted] Otherwise:
   - Effect: a new card `<card>`: `title` trimmed, in `todo`, at the
     position after its last card.
   - Result: `card: /model/card`, `<card>`.

## Move card

Records the progress or the priority of a card.

Inputs:
- `card: /model/card`
- `direction: one of up, down, left, right`

Cases:
1. [missing] When `card` names no card.
2. [up]
   - When all of:
     - `direction` is `up`;
     - `card` is not at the top of its column.
   - Effect: `card` swaps positions with the card above it.
   - Result: `card: /model/card`, `card`.
3. [down]
   - When all of:
     - `direction` is `down`;
     - `card` is not at the bottom of its column.
   - Effect: `card` swaps positions with the card below it.
   - Result: `card: /model/card`, `card`.
4. [left]
   - When all of:
     - `direction` is `left`;
     - `card` is not in `todo`.
   - Effect:
     - `card` is in the previous column, at the position after its
       last card;
     - in the column it left, the cards below it move up one
       position.
   - Result: `card: /model/card`, `card`.
5. [right]
   - When all of:
     - `direction` is `right`;
     - `card` is not in `done`.
   - Effect:
     - `card` is in the next column, at the position after its last
       card;
     - in the column it left, the cards below it move up one
       position.
   - Result: `card: /model/card`, `card`.
6. [edge] Otherwise.

## Delete card

Inputs:
- `card: /model/card`

Cases:
1. [missing] When `card` names no card.
2. [removed] Otherwise:
   - Effect:
     - `card` is no longer stored;
     - in its column, the cards below it move up one position.
