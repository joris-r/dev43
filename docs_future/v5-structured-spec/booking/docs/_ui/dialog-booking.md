# Dialog Booking

Given `room: /bookings/model/room` and
`start: /model/instant`.

- [room] The room's name.
- [start] Choice of the quarter hours of the day not started, holding
  `start`.
- [end] Choice of the quarter hours up to 4 hours after [start] and up
  to 20:00, holding one hour after [start], or 20:00.
- [title] Title field, empty.
- [message] By case:
  - after [book:past], "This slot has started. Choose another.";
  - after [book:taken], "This slot was just booked. Choose another.";
  - after [book:unknown-room], "This room no longer exists."
- [book] Button "Book".
  - Runs /bookings/operations/book.
- [close] Button "Close": closes.

Book, by case:
- [book:booked] Closes; Page Day reloads its data.
- [book:unknown-room] [message] shown, [book] disabled.
- [!book:invalid] Nothing: [start] and [end] offer only valid slots.
- [book:past] [message] shown.
- [book:taken] [message] shown.
