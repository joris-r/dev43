# Page Day

At `/day/<date>`; `/` shows today, and a `<date>` not a date
goes to `/`.

Data: /bookings/operations/show-day, on arrival and every 60
seconds.

- [header] Component Header.
- [nav]
  - [previous] Link "Previous day": goes to Page Day, the date before.
  - [date] The date.
  - [next] Link "Next day": goes to Page Day, the date after.
- [grid] One column per room of `rooms`, one row per quarter hour from
  08:00 to 20:00.
  - [room] Column head: the room's name and capacity.
  - [slot] A free quarter hour: opens [form] with its room and start;
    greyed and inert once started.
  - [own] Each booking of `own`, over its quarter hours: its title.
    - [cancel] Button "Cancel", if not started: opens [dialog] with
      the booking.
  - [busy] Each slot of `busy`, over its quarter hours: "Booked".
- [form] Dialog Booking.
- [dialog] Dialog Cancel.

- [text] Titles are shown as plain text.

Show day, by case:
- [data:day] Shown.
