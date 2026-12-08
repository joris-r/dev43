# UI

## Day

At `/` for the current date, and at `/day/<date>`.

States:
1. [viewing] No form or dialog open.
2. [booking] The booking form open.
3. [cancelling] The cancel dialog open.

Shows, top to bottom:
1. [header] The date, "Previous day" and "Next day" links, an
   "Account" link.
2. [grid] One column per room of `rooms`, headed by its name and
   capacity; one row per quarter hour from 08:00 to 20:00.
3. [own] Each booking of `own` over its quarter hours, with its title,
   and a "Cancel" button if it has not started.
4. [busy] Each slot of `busy` over its quarter hours, as "Booked".
5. [form] Booking form, given the room and the quarter hour selected,
   in booking.
6. [dialog] Cancel dialog, given the booking whose "Cancel" was
   pressed, in cancelling.

- [started] Quarter hours already started are greyed.
- [text] Titles are shown as plain text.

Transitions:
- [bad-date] On arrival at `/day/<date>`, `<date>` not a date: to Day
  at `/`, viewing.
- [load] On arrival, and every 60 seconds in viewing: runs
  /bookings/operations/show-day with the date shown as `date`, by its
  case:
  - [load:day] To viewing, showing `rooms`, `own` and `busy`.
- [previous] In viewing, "Previous day": to Day at the date before,
  viewing.
- [next] In viewing, "Next day": to Day at the date after, viewing.
- [account] In viewing, "Account": to Account, viewing.
- [select] In viewing, a free quarter hour not started: to booking.
- [booked] In booking, when Booking form sends `booked`: as [load].
- [close-form] In booking, when Booking form sends `done`: to viewing.
- [ask] In viewing, "Cancel" on a booking: to cancelling.
- [close-dialog] In cancelling, when Cancel dialog sends `done`: as
  [load].

## Booking form

Component, given `room: /bookings/model/room` and
`start: /model/instant`.

States:
1. [editing] No message.
2. [no-title] The title field is not a title.
3. [taken] The slot was booked meanwhile.
4. [started] The slot has started.
5. [gone] The room no longer exists.

Shows, top to bottom:
1. [room] The room's name.
2. [start] Start: a choice of the quarter hours of the day not started,
   holding `start`.
3. [end] End: a choice of the quarter hours up to 4 hours after the
   start and up to 20:00, holding one hour after the start, or 20:00.
4. [title] A title field, empty.
5. [message] By state:
   - in no-title, "Give a title of 1 to 80 characters.";
   - in taken, "This slot was just booked. Choose another.";
   - in started, "This slot has started. Choose another.";
   - in gone, "This room no longer exists.".
6. [buttons] "Book", "Close".

Transitions:
- [close] In any state, "Close": sends `done`.
- [check] In any state except gone, "Book" with the title field not a
  title: to no-title.
- [book] In any state except gone, "Book" with a title: runs
  /bookings/operations/book with `room`, the start, the end and the
  title, by its case:
  - [book:booked] Sends `booked`.
  - [book:unknown-room] To gone.
  - [!book:invalid] To editing. The choices offer only valid slots.
  - [book:past] To started.
  - [book:taken] To taken.

## Cancel dialog

Component, given `booking: /bookings/model/booking`.

States:
1. [asking] No message.
2. [gone] The booking no longer exists, or is not the user's.
3. [started] The booking has started.

Shows, top to bottom:
1. [question] "Cancel `<title>`, `<room>`, `<start>` to `<end>`?",
   with the booking's title, room name, start and end times.
2. [message] By state:
   - in gone, "This booking no longer exists.";
   - in started, "This booking has started.".
3. [buttons] "Cancel booking" in asking, and "Keep".

Transitions:
- [keep] In any state, "Keep": sends `done`.
- [confirm] In asking, "Cancel booking": runs
  /bookings/operations/cancel with `booking` as `id`, by its case:
  - [confirm:cancelled] Sends `done`.
  - [confirm:unknown] To gone.
  - [confirm:not-owner] To gone.
  - [confirm:started] To started.
