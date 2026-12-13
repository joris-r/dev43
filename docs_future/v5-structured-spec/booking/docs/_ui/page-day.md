# Page Day

At `/day/<date>`; `/` shows today, and a `<date>` not a date
goes to `/`.

- [header] Component Header.
- [nav]
  - [previous] Link "Previous day".
  - [date] The date.
  - [next] Link "Next day".
- [grid] The day of the last [data:day], empty before it: one column
  per room of `rooms`, one row per quarter hour from 08:00 to 20:00.
  - [room] Column head: the room's name and capacity.
  - [slot] A free quarter hour; greyed and inert once started.
  - [own] Each booking of `own`, over its quarter hours: its title.
    - [cancel] Button "Cancel", if not started.
  - [busy] Each slot of `busy`, over its quarter hours: "Booked".
- [form] Dialog Booking, closed.
- [dialog] Dialog Cancel, closed.

- [text] Titles are shown as plain text.

Events:
- [arrive] Runs /bookings/operations/show-day.
- [tick] Every 60 seconds: runs /bookings/operations/show-day.
- [data:day] [grid] shows its result.
- [previous:click] Goes to Page Day, the date before.
- [next:click] Goes to Page Day, the date after.
- [slot:click] Opens [form] with its room and start.
- [cancel:click] Opens [dialog] with the booking.
- [form:close] Runs /bookings/operations/show-day.
- [dialog:close] Runs /bookings/operations/show-day.
