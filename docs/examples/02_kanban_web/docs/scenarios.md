# Kanban: scenarios

## First card

Start:
- The board is empty, open in the user's browser.

Steps:
1. The user types "write tests" and presses Enter.
2. The card appears in To do, and the field is empty again.
3. They click the card, then "→", twice: the card is in Done.
4. They click the card: its Move pad has only "←" enabled.

## Clearing done work

Start:
- The board, open in the user's browser, holds "write tests" in Done.

Steps:
1. The user clicks "×" on it.
2. The board is empty.
3. They reload the page: the board is still empty.

## Prioritizing

Start:
- The board is open in the user's browser.
- To do holds "write tests", then "fix bug".

Steps:
1. The user clicks "fix bug", then "↑".
2. To do shows "fix bug", then "write tests".
3. They reload the page: the order is kept.

## Foreign page

Plays:
- /security/the-http-interface/foreign-page

Start:
- The board, open in the user's browser, holds only "write tests".
- A Foreign page is open in the same browser.

Steps:
1. The foreign page sends `POST /cards` with `{"title": "spam"}` as
   plain text.
2. It is refused, 403.
3. The user reloads the page: the board holds only "write tests".
