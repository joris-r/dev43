# Page Day

At `/day/<date>`; `/` shows today, and a `<date>` not a date
goes to `/`.

## View

1. [header] Component Header.
2. [nav]
   1. [previous] Link "Previous day".
   2. [date] The date.
   3. [next] Link "Next day".
3. [grid] The day of the last ./events/show/day, empty before it:
   one column per room of `rooms`, one row per quarter hour from
   08:00 to 20:00.
   1. [room] Column head: the room's name and capacity.
   2. [slot] A free quarter hour; greyed and inert once started.
   3. [own] Each booking of `own`, over its quarter hours: its title.
      1. [cancel] Button "Cancel", if not started.
   4. [busy] Each slot of `busy`, over its quarter hours: "Booked".
4. [form] Dialog Booking, closed.
5. [message] Initially hidden.
6. [dialog] Dialog Cancel, closed.

- [text] Titles are shown as plain text.

## Events

- [show] On any of:
  - arrival
  - every 60 seconds
  - close of ./view/form
  - close of ./view/dialog

  Does:
  - runs /bookings/operations/show-day

  Outcomes:
  - [day]
    - ./view/grid shows its result
    - ./view/message hidden
  - [no-answer]
    - ./view/message shows "The day cannot be updated now."

- [previous] On click on ./view/previous:
  - goes to Page Day, the date before

- [next] On click on ./view/next:
  - goes to Page Day, the date after

- [slot] On click on a ./view/slot:
  - opens ./view/form with its room and start

- [cancel] On click on a ./view/cancel:
  - opens ./view/dialog with its booking
