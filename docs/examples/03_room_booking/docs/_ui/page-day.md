# Room booking: Page Day

Route:
- `/day/<date>`; `/` shows today, and a `<date>` not a date
  goes to `/`.

View:
1. [header] Component Header.
2. [nav]
   1. [previous] Link "Previous day".
   2. [date] The date.
   3. [next] Link "Next day".
3. [grid] The day of the last ./show/day, empty before it:
   one column per room of `rooms`, one row per quarter hour from
   08:00 to 20:00.
   1. [room] Column head: the room's name and capacity.
   2. [slot] A free quarter hour; greyed and inert once started.
   3. [own] Each booking of `own`, over its quarter hours: its title.
      1. [cancel] Button "Cancel", if not started.
      2. [email-failed] "The confirmation email may not have been sent.",
         if its `email_failed`.
   4. [busy] Each slot of `busy`, over its quarter hours: "Booked".
4. [form] Dialog Booking, closed.
5. [message] Initially hidden.
6. [dialog] Dialog Cancel, closed.

Rules:
- [text] Titles are shown as plain text.
- [fit] ./grid fits a screen 1280 px wide without scrolling sideways, up to
  8 rooms.

## show

On:
- arrival
- every 60 seconds
- close of ./form
- close of ./dialog
- /ui/dialog-booking/book-click/lost
- /ui/dialog-cancel/confirm-click/lost

Does:
- calls /api-http/show-day

Outcomes:
- [day]
  - ./grid shows its result
  - ./message hidden

Failure:
- [lost]
  - ./message shows "The day cannot be updated now."

## previous-click

On:
- click on ./previous

Does:
- goes to Page Day, the date before

## next-click

On:
- click on ./next

Does:
- goes to Page Day, the date after

## slot-click

On:
- click on a ./slot

Does:
- opens ./form with its room and start

## cancel-click

On:
- click on a ./cancel

Does:
- opens ./dialog with its booking
